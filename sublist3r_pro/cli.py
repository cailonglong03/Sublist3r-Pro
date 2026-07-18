"""CLI entry point: argument parsing and invocation."""

import sys
import argparse
import time

from . import __version__
from .colors import Colors
from .utils import validate_domain
from .core import run_pipeline
from .outputs import get_formatter


def parse_args(args=None):
    parser = argparse.ArgumentParser(
        description='Sublist3r-Pro - Enhanced subdomain enumeration tool',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  sublist3r-pro -d example.com
  sublist3r-pro -d example.com -b --verbose
  sublist3r-pro -d example.com -f json -o result.json
  sublist3r-pro -d example.com --html -o report.html
  sublist3r-pro -d example.com -e google,bing,virustotal
        """,
    )

    # Target
    parser.add_argument('-d', '--domain', help='Target domain (e.g. example.com)')

    # Engine selection
    parser.add_argument('-e', '--engines', help='Comma-separated list of engines to use')
    parser.add_argument('-b', '--bruteforce', action='store_true',
                        help='Enable subbrute brute force module')

    # Output format
    parser.add_argument('-f', '--format', choices=['txt', 'json', 'csv', 'html'],
                        default='txt', help='Output format (default: txt)')
    parser.add_argument('--json', action='store_true', help='Shortcut for --format json')
    parser.add_argument('--html', action='store_true', help='Shortcut for --format html')
    parser.add_argument('-o', '--output', help='Save results to file')

    # Enrichment
    parser.add_argument('--no-enrich', action='store_true',
                        help='Skip enrichment (DNS resolve, HTTP probe, CDN detect)')

    # Bruteforce
    parser.add_argument('--max-brute', type=int, default=10000,
                        help='Max words for DNS brute force (default: 10000, 0=all)')

    # Other
    parser.add_argument('-v', '--verbose', action='store_true', help='Verbose output')
    parser.add_argument('-t', '--threads', type=int, default=10,
                        help='Number of threads (default: 10)')
    parser.add_argument('--version', action='store_true', help='Show version and exit')

    return parser.parse_args(args)


def interactive():
    # Parse args (handles --version)
    if '--version' in sys.argv:
        print(f'Sublist3r-Pro v{__version__}')
        return

    args = parse_args()
    domain = args.domain

    # Domain is required
    if not domain:
        print('[!] No domain specified. Use -d <domain>')
        sys.exit(1)

    # Validate domain
    if not validate_domain(domain):
        print(f'[!] Invalid domain format: {domain}')
        print('    Example: example.com')
        sys.exit(1)

    # Handle format shortcuts
    output_format = args.format
    if args.json:
        output_format = 'json'
    if args.html:
        output_format = 'html'

    # Parse engine list
    engines = None
    if args.engines:
        engines = [e.strip() for e in args.engines.split(',') if e.strip()]

    # Print banner
    print(Colors.banner())
    print(f'[*] Target: {Colors.info(domain)}')
    print(f'[*] Engines: {len(engines) if engines else "all"}')
    print(f'[*] Enrichment: {Colors.success("ON") if not args.no_enrich else Colors.error("OFF")}')
    print()

    # Run pipeline
    start_time = time.time()

    try:
        max_brute = args.max_brute if args.max_brute > 0 else None
        results = run_pipeline(
            domain=domain,
            engines=engines,
            enable_bruteforce=args.bruteforce,
            enable_enrich=not args.no_enrich,
            verbose=args.verbose,
            threads=args.threads,
            max_brute_words=max_brute if max_brute else 0,
        )
    except KeyboardInterrupt:
        print(f'\n{Colors.error("[!] Interrupted by user")}')
        sys.exit(1)

    elapsed = time.time() - start_time

    # Sort results
    from .utils import subdomain_sorting_key
    results.sort(key=lambda r: subdomain_sorting_key(r.subdomain))

    # Count alive
    alive_count = sum(1 for r in results if r.is_alive())
    cdn_count = sum(1 for r in results if r.cdn_name)

    # Print terminal summary
    print(f'\n{Colors.header("═══ Summary ═══")}')
    print(f'  Total subdomains found:  {Colors.info(str(len(results)))}')
    print(f'  Alive (resolved/HTTP):   {Colors.success(str(alive_count))}')
    print(f'  Behind CDN/WAF:          {Colors.cdn_badge(str(cdn_count))}')
    print(f'  Scan duration:           {elapsed:.1f}s')
    print()

    # Print results in terminal
    if args.verbose:
        print(Colors.header(f"{'Subdomain':<40} {'IP':<16} {'Status':<7} {'Title':<30} {'CDN'}"))
        print('-' * 120)
        for r in results:
            ip = r.ip_addresses[0] if r.ip_addresses else '-'
            status = str(r.http_status) if r.http_status else '-'
            title = f'"{r.page_title[:27]}..."' if r.page_title and len(r.page_title) > 30 else (f'"{r.page_title}"' if r.page_title else '-')
            cdn = r.cdn_name or '-'
            icon = Colors.status_icon(r.http_status)
            print(f'{icon} {r.subdomain:<38} {ip:<16} {status:<7} {title:<30} {cdn}')

    # Output to file
    if args.output:
        try:
            formatter = get_formatter(output_format)
            output_content = formatter.format(results, domain, {
                'total': len(results),
                'alive': alive_count,
                'cdn': cdn_count,
                'elapsed': elapsed,
                'tool_version': __version__,
            })
            with open(args.output, 'w', encoding='utf-8') as f:
                f.write(output_content)
            print(f'\n{Colors.success("[+]")} Results saved to: {Colors.info(args.output)}')
        except Exception as e:
            print(f'{Colors.error("[!]")} Failed to write output: {e}')
    elif output_format != 'txt':
        # Print non-txt output to stdout if no file specified
        formatter = get_formatter(output_format)
        output_content = formatter.format(results, domain, {
            'total': len(results),
            'alive': alive_count,
            'cdn': cdn_count,
            'elapsed': elapsed,
            'tool_version': __version__,
        })
        print(output_content)


if __name__ == '__main__':
    interactive()
