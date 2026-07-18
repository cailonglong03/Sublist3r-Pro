"""Pipeline orchestrator: discovery → dedup → enrich → output."""

import sys
import os
import multiprocessing
from typing import List, Optional

from .models import SubdomainResult
from .engines import get_all, get_by_names
from .enhancers.resolver import resolve_subdomains
from .enhancers.http_probe import probe_http
from .enhancers.cdn_detect import detect_cdn


def discover_subdomains(
    domain: str,
    engines: Optional[List[str]] = None,
    enable_bruteforce: bool = False,
    verbose: bool = False,
    threads: int = 10,
    max_brute_words: int = 10000,
) -> List[SubdomainResult]:
    """Phase 1: Run search engine discovery.

    Multiprocess engines communicate via a Manager().list() of strings
    (not SubdomainResult objects) to avoid serialization issues.
    Single-threaded engines run inline.
    """
    manager = multiprocessing.Manager()
    subdomain_strings = manager.list()  # shared list of "subdomain|engine_name"

    # Select engines
    if engines:
        engine_classes = get_by_names(engines)
    else:
        engine_classes = get_all()

    if not engine_classes:
        print("[!] No engines selected.")
        return []

    # Start each engine
    processes = []
    single_threaded = []
    for name, cls in engine_classes.items():
        try:
            # Multiprocess engines expect (domain, shared_queue, verbose)
            # Single-threaded engines expect (domain, queue_or_None, verbose)
            enum = cls(domain, subdomain_strings, verbose)
            if hasattr(enum, 'start') and hasattr(enum, 'daemon'):
                enum.daemon = True
                enum.start()
                processes.append(enum)
            else:
                single_threaded.append(enum)
        except Exception as e:
            print(f"[!] Failed to start engine '{name}': {e}")

    # Wait for multiprocess engines (with timeout per engine)
    for p in processes:
        p.join(timeout=45)
        if p.is_alive():
            p.terminate()
            if verbose:
                print(f"[!] Engine process '{p.engine_name}' timed out, terminated")

    # Run single-threaded engines sequentially
    for enum in single_threaded:
        try:
            results = enum.enumerate()
            count = len(results)
            if count > 0 or verbose:
                print(f"[*] {enum.engine_name} returned {count} subdomains")
            for r in results:
                subdomain_strings.append(f"{r.subdomain}|{r.engine_name}")
        except Exception as e:
            print(f"[!] Engine '{enum.engine_name}' error: {e}")

    # Collect results from string list
    seen: dict = {}
    for entry in list(subdomain_strings):
        parts = entry.split('|', 1)
        if len(parts) != 2:
            continue
        sub, src = parts[0].strip(), parts[1].strip()
        if not sub or not src:
            continue
        if sub in seen:
            if src not in seen[sub].source_engines:
                seen[sub].source_engines.append(src)
        else:
            seen[sub] = SubdomainResult(subdomain=sub, domain=domain, source_engines=[src])

    results = list(seen.values())

    if verbose:
        print(f"[*] Engines found {len(results)} unique subdomains before brute force")

    # Phase 1b: DNS brute force (replaces subbrute for Python 3.14+ compatibility)
    if enable_bruteforce:
        try:
            import os
            import dns.resolver
            import socket
            from concurrent.futures import ThreadPoolExecutor, as_completed
            subbrute_dir = os.path.join(os.path.dirname(__file__), '..', 'subbrute')
            names_file = os.path.join(subbrute_dir, 'names.txt')
            resolvers_file = os.path.join(subbrute_dir, 'resolvers.txt')
            existing = set(r.subdomain for r in results)
            ns_list = []
            with open(resolvers_file) as f:
                for line in f:
                    line = line.strip()
                    if line and not line.startswith('#'):
                        ns_list.append(line)
            names_list = []
            with open(names_file) as f:
                for line in f:
                    w = line.strip()
                    if w:
                        names_list.append(w)
            if verbose:
                print(f"[*] DNS brute force: {len(names_list)} words, {len(ns_list)} resolvers")
            resolver = dns.resolver.Resolver(configure=False)
            resolver.nameservers = ns_list[:5]
            resolver.timeout = 3
            resolver.lifetime = 5
            def _resolve(name):
                fqdn = f"{name}.{domain}"
                if fqdn in existing:
                    return None
                try:
                    answers = resolver.resolve(fqdn, 'A')
                    return fqdn
                except Exception:
                    return None
            brute_found = []
            with ThreadPoolExecutor(max_workers=50) as pool:
                # 使用完整词表，通过 max_workers 控制并发
                # 分批提交避免 OOM
                # 限制爆破词数量，避免 DNS 限流和耗时过长
                # max_brute_words=0 或 None 表示使用全部词表
                brute_words = names_list
                if max_brute_words and max_brute_words > 0 and max_brute_words < len(brute_words):
                    brute_words = names_list[:max_brute_words]
                if verbose:
                    print(f"[*] Brute forcing {len(brute_words)} words...")
                batch_size = 5000
                for i in range(0, len(brute_words), batch_size):
                    batch = brute_words[i:i+batch_size]
                    batch = names_list[i:i+batch_size]
                    futures = {pool.submit(_resolve, w): w for w in batch}
                    for future in as_completed(futures):
                        try:
                            r = future.result(timeout=10)
                            if r:
                                brute_found.append(r)
                                if verbose:
                                    print(f"[Brute] {r}")
                        except Exception:
                            pass
                for future in as_completed(futures):
                    try:
                        r = future.result(timeout=10)
                        if r:
                            brute_found.append(r)
                            if verbose:
                                print(f"[Brute] {r}")
                    except Exception:
                        pass
            if verbose:
                print(f"[*] DNS brute force found {len(brute_found)} subdomains")
            for sub in brute_found:
                if sub not in seen:
                    r = SubdomainResult(subdomain=sub, domain=domain, source_engines=['DNS Brute'])
                    seen[sub] = r
                    results.append(r)
        except Exception as e:
            print(f"[!] Subbrute error: {e}")

    return results


def enrich_results(results: List[SubdomainResult], verbose: bool = False) -> List[SubdomainResult]:
    if not results:
        return results
    if verbose:
        print("[*] Resolving DNS...")
    results = resolve_subdomains(results)
    if verbose:
        print("[*] Probing HTTP endpoints...")
    results = probe_http(results)
    if verbose:
        print("[*] Detecting CDN/WAF...")
    results = detect_cdn(results)
    return results


def run_pipeline(
    domain: str,
    engines: Optional[List[str]] = None,
    enable_bruteforce: bool = False,
    enable_enrich: bool = True,
    verbose: bool = False,
    threads: int = 10,
    max_brute_words: int = 10000,
) -> List[SubdomainResult]:
    results = discover_subdomains(domain, engines, enable_bruteforce, verbose, threads, max_brute_words=max_brute_words)
    if enable_enrich:
        results = enrich_results(results, verbose)
    return results
