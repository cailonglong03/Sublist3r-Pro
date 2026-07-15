"""DNS resolution for subdomains (A, AAAA, CNAME records)."""

from concurrent.futures import ThreadPoolExecutor, as_completed
from typing import List

from ..models import SubdomainResult


def _resolve_single(result: SubdomainResult) -> SubdomainResult:
    """Resolve A/AAAA/CNAME records for a single subdomain."""
    import socket

    host = result.subdomain
    ips = []
    cnames = []

    # A records
    try:
        info = socket.getaddrinfo(host, 80)
        for addr in info:
            ip = addr[4][0]
            if ip not in ips:
                ips.append(ip)
    except (socket.gaierror, OSError):
        pass

    # Try CNAME via socket.getaddrinfo doesn't give CNAME directly
    # Use dnspython for detailed record types
    try:
        import dns.resolver
        try:
            answers = dns.resolver.resolve(host, 'A')
            for r in answers:
                ip = r.to_text()
                if ip not in ips:
                    ips.append(ip)
        except Exception:
            pass

        try:
            answers = dns.resolver.resolve(host, 'CNAME')
            for r in answers:
                cname = r.to_text().rstrip('.')
                if cname not in cnames:
                    cnames.append(cname)
        except Exception:
            pass
    except ImportError:
        pass

    result.ip_addresses = ips
    result.cname = cnames
    return result


def resolve_subdomains(results: List[SubdomainResult], max_workers: int = 20) -> List[SubdomainResult]:
    """Resolve DNS for all subdomains in parallel."""
    if not results:
        return results

    with ThreadPoolExecutor(max_workers=max_workers) as executor:
        futures = {executor.submit(_resolve_single, r): i for i, r in enumerate(results)}
        for future in as_completed(futures):
            idx = futures[future]
            try:
                results[idx] = future.result()
            except Exception:
                pass

    return results
