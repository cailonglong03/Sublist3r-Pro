#!/usr/bin/env python3
"""
用 sublist3r-pro 的 enrichment 能力富化 subfinder 的扫描结果。

用法:
  # subfinder 扫完 → 管道给本脚本
  ~/tools/subfinder -d target.com -silent | python3 enrich_subfinder.py -o report.csv

  # 或从文件读取
  python3 enrich_subfinder.py -i subfinder_domains.txt -o enriched.csv

  # 输出所有信息（默认只输出 CSV）
  python3 enrich_subfinder.py -i domains.txt -o report.csv --verbose

输出 CSV 列:
  subdomain, ip_addresses, http_status, content_length, page_title, cdn, cname, takeover
"""
import argparse
import csv
import sys
import os

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from sublist3r_pro.models import SubdomainResult
from sublist3r_pro.enhancers.resolver import resolve_subdomains
from sublist3r_pro.enhancers.http_probe import probe_http
from sublist3r_pro.enhancers.cdn_detect import detect_cdn
from sublist3r_pro.enhancers.takeover import check_takeover


def main():
    parser = argparse.ArgumentParser(description='Enrich subfinder results with sublist3r-pro')
    parser.add_argument('-i', '--input', help='Input file (one domain per line, default: stdin)')
    parser.add_argument('-o', '--output', default='enriched.csv', help='Output CSV file')
    parser.add_argument('--verbose', action='store_true', help='Show progress')
    args = parser.parse_args()

    # 读取域名
    if args.input:
        with open(args.input) as f:
            domains = [line.strip() for line in f if line.strip()]
    else:
        domains = [line.strip() for line in sys.stdin if line.strip()]

    print(f'[*] Loaded {len(domains)} subdomains', file=sys.stderr)

    # 构建 SubdomainResult 对象
    results = [SubdomainResult(subdomain=d, domain='') for d in domains]

    # 阶段 1: DNS 解析
    if args.verbose:
        print('[*] Resolving DNS...', file=sys.stderr)
    results = resolve_subdomains(results)

    # 阶段 2: HTTP 探活
    if args.verbose:
        print('[*] Probing HTTP...', file=sys.stderr)
    results = probe_http(results)

    # 阶段 3: CDN 检测
    if args.verbose:
        print('[*] Detecting CDN/WAF...', file=sys.stderr)
    results = detect_cdn(results)

    # 阶段 4: 接管检测
    if args.verbose:
        print('[*] Checking takeover...', file=sys.stderr)
    results = check_takeover(results)

    # 统计
    alive = sum(1 for r in results if r.is_alive())
    takeover = sum(1 for r in results if r.takeover_vulnerable)
    print(f'[*] Alive: {alive}/{len(results)}, Takeover: {takeover}', file=sys.stderr)

    # 输出 CSV
    with open(args.output, 'w', newline='', encoding='utf-8') as f:
        writer = csv.writer(f)
        writer.writerow(['subdomain', 'ip_addresses', 'http_status', 'content_length', 'page_title', 'cdn', 'cname', 'takeover'])
        for r in results:
            title = (r.page_title or '').replace('\n', ' ').replace('\r', '')
            writer.writerow([
                r.subdomain,
                ';'.join(r.ip_addresses),
                r.http_status or '',
                r.content_length or '',
                title,
                r.cdn_name or '',
                ';'.join(r.cname),
                'Yes' if r.takeover_vulnerable else 'No',
            ])

    print(f'[+] Enriched results saved to: {args.output}', file=sys.stderr)


if __name__ == '__main__':
    main()
