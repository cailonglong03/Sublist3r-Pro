"""Self-contained HTML report generator with embedded CSS."""

import time
from typing import List, Optional
from ..models import SubdomainResult
from .base import BaseFormatter


class HtmlFormatter(BaseFormatter):
    """Produces a single-file HTML report with summary cards, bar chart, and searchable table."""

    def format(
        self,
        results: List[SubdomainResult],
        domain: str,
        scan_metadata: Optional[dict] = None,
    ) -> str:
        if scan_metadata is None:
            scan_metadata = {}

        total = scan_metadata.get('total', len(results))
        alive = scan_metadata.get('alive', sum(1 for r in results if r.is_alive()))
        cdn = scan_metadata.get('cdn', sum(1 for r in results if r.cdn_name))
        elapsed = scan_metadata.get('elapsed', 0)

        # Engine breakdown
        engine_counts = {}
        for r in results:
            for eng in r.source_engines:
                engine_counts[eng] = engine_counts.get(eng, 0) + 1

        max_count = max(engine_counts.values()) if engine_counts else 1
        engine_rows = ''
        for eng, count in sorted(engine_counts.items(), key=lambda x: -x[1]):
            pct = int(count / max_count * 30)
            engine_rows += f'<tr><td>{eng}</td><td><span class="bar" style="width:{pct}ch"></span>{count}</td></tr>\n'

        # Results table rows
        table_rows = ''
        for i, r in enumerate(results, 1):
            ips = ', '.join(r.ip_addresses) if r.ip_addresses else '-'
            status = str(r.http_status) if r.http_status else '-'
            status_class = self._status_class(r.http_status)
            title = r.page_title or '-'
            cdn_name = r.cdn_name or '-'
            cdn_class = f'cdn-{r.cdn_name.lower().replace(" ", "-")}' if r.cdn_name else ''
            takeover = '⚠ VULNERABLE' if r.takeover_vulnerable else 'Safe'
            takeover_class = 'badge-danger' if r.takeover_vulnerable else 'badge-safe'
            sources = ', '.join(r.source_engines)

            table_rows += f'''<tr>
                <td>{i}</td>
                <td class="cell-subdomain">{r.subdomain}</td>
                <td><code>{ips}</code></td>
                <td><span class="badge badge-{status_class}">{status}</span></td>
                <td class="cell-title">{self._escape(title)}</td>
                <td><span class="cdn-badge {cdn_class}">{cdn_name}</span></td>
                <td><span class="{takeover_class}">{takeover}</span></td>
                <td class="cell-source">{sources}</td>
            </tr>\n'''

        return f'''<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>Sublist3r-Pro Report - {self._escape(domain)}</title>
<style>
* {{ margin: 0; padding: 0; box-sizing: border-box; }}
body {{
    font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
    background: #f0f2f5; color: #1a2332; font-size: 14px; line-height: 1.5;
}}
.header {{
    background: linear-gradient(135deg, #1a2332 0%, #2c3e50 100%);
    color: #fff; padding: 28px 36px;
}}
.header h1 {{ font-size: 22px; font-weight: 600; margin-bottom: 6px; }}
.header .meta {{ color: rgba(255,255,255,0.6); font-size: 13px; }}
.header .meta span {{ margin-right: 20px; }}
.container {{ max-width: 1280px; margin: 0 auto; padding: 20px; }}

.cards {{ display: flex; gap: 16px; margin-bottom: 24px; flex-wrap: wrap; }}
.card {{
    flex: 1; min-width: 140px; background: #fff; border-radius: 10px;
    padding: 18px 20px; box-shadow: 0 1px 4px rgba(0,0,0,0.08);
}}
.card .num {{ font-size: 32px; font-weight: 700; line-height: 1.2; }}
.card .label {{ font-size: 12px; color: #889; margin-top: 4px; }}
.card-total .num {{ color: #3b7dd8; }}
.card-alive .num {{ color: #27ae60; }}
.card-cdn .num {{ color: #e67e22; }}
.card-time .num {{ color: #8e44ad; font-size: 24px; }}

.section {{ background: #fff; border-radius: 10px; padding: 20px; margin-bottom: 20px; box-shadow: 0 1px 4px rgba(0,0,0,0.08); }}
.section h2 {{ font-size: 16px; font-weight: 600; margin-bottom: 14px; color: #1a2332; border-left: 3px solid #3b7dd8; padding-left: 10px; }}

table.engine-table {{ width: 100%; border-collapse: collapse; font-size: 13px; }}
table.engine-table td {{ padding: 4px 8px; }}
.bar {{
    display: inline-block; height: 14px; background: #3b7dd8; border-radius: 3px;
    margin-right: 8px; vertical-align: middle; min-width: 4px;
}}

table.result-table {{ width: 100%; border-collapse: collapse; font-size: 13px; }}
table.result-table th {{
    background: #f7f8fa; text-align: left; padding: 10px 8px;
    font-weight: 600; color: #556; border-bottom: 2px solid #e8ecf0; white-space: nowrap; cursor: pointer;
}}
table.result-table th:hover {{ color: #3b7dd8; }}
table.result-table td {{ padding: 8px; border-bottom: 1px solid #f0f2f5; vertical-align: middle; }}
table.result-table tr:hover {{ background: #f8faff; }}
.cell-subdomain {{ font-weight: 500; color: #1a2332; }}
.cell-title {{ color: #667; max-width: 240px; overflow: hidden; text-overflow: ellipsis; white-space: nowrap; }}
.cell-source {{ font-size: 11px; color: #889; }}
code {{ background: #f0f2f5; padding: 1px 5px; border-radius: 3px; font-size: 12px; }}

.badge {{ display: inline-block; padding: 1px 8px; border-radius: 10px; font-size: 11px; font-weight: 600; }}
.badge-2xx {{ background: #e8f5e9; color: #2e7d32; }}
.badge-3xx {{ background: #e3f2fd; color: #1565c0; }}
.badge-4xx {{ background: #fff3e0; color: #e65100; }}
.badge-5xx {{ background: #fbe9e7; color: #c62828; }}
.badge-none {{ background: #f5f5f5; color: #999; }}
.badge-info {{ background: #e8eaf6; color: #283593; }}

.cdn-badge {{ font-size: 11px; padding: 1px 6px; border-radius: 8px; }}
.cdn-badge.cdn-cloudflare {{ background: #fef3c7; color: #d97706; }}
.cdn-badge.cdn-cloudfront {{ background: #e0f2fe; color: #0369a1; }}

.badge-danger {{ color: #c62828; font-weight: 600; font-size: 11px; }}
.badge-safe {{ color: #2e7d32; font-size: 11px; }}

.search-bar {{ margin-bottom: 12px; display: flex; gap: 8px; align-items: center; }}
.search-bar input {{
    flex: 1; padding: 7px 12px; border: 1px solid #d0d4dc; border-radius: 6px;
    font-size: 13px; outline: none;
}}
.search-bar input:focus {{ border-color: #3b7dd8; box-shadow: 0 0 0 2px rgba(59,125,216,0.15); }}

.footer {{ text-align: center; padding: 20px; color: #889; font-size: 12px; }}
</style>
</head>
<body>

<div class="header">
    <h1>🔍 Sublist3r-Pro Subdomain Report</h1>
    <div class="meta">
        <span>Target: <strong>{self._escape(domain)}</strong></span>
        <span>Generated: {time.strftime("%Y-%m-%d %H:%M:%S")}</span>
        <span>Duration: {elapsed:.1f}s</span>
        <span>v{scan_metadata.get('tool_version', '1.1.0')}</span>
    </div>
</div>

<div class="container">

<div class="cards">
    <div class="card card-total"><div class="num">{total}</div><div class="label">Total Subdomains</div></div>
    <div class="card card-alive"><div class="num">{alive}</div><div class="label">Alive (Resolved/HTTP)</div></div>
    <div class="card card-cdn"><div class="num">{cdn}</div><div class="label">Behind CDN/WAF</div></div>
    <div class="card card-time"><div class="num">{elapsed:.1f}s</div><div class="label">Scan Duration</div></div>
</div>

<div class="section">
    <h2>Engine Source Breakdown</h2>
    <table class="engine-table">
        {engine_rows}
    </table>
</div>

<div class="section">
    <h2>Results ({total} subdomains)</h2>
    <div class="search-bar">
        <input type="text" id="searchInput" onkeyup="filterTable()" placeholder="Search subdomains, IPs, titles...">
        <span style="color:#889;font-size:12px;">{alive} alive — {cdn} behind CDN</span>
    </div>
    <table class="result-table" id="resultTable">
        <thead>
            <tr>
                <th>#</th>
                <th>Subdomain</th>
                <th>IP Address</th>
                <th>Status</th>
                <th>Title</th>
                <th>CDN/WAF</th>
                <th>Takeover</th>
                <th>Source</th>
            </tr>
        </thead>
        <tbody>
            {table_rows}
        </tbody>
    </table>
</div>

</div>

<div class="footer">
    Generated by Sublist3r-Pro | {self._escape(domain)} | {time.strftime("%Y-%m-%d %H:%M:%S")}
</div>

<script>
function filterTable() {{
    var input = document.getElementById('searchInput');
    var filter = input.value.toUpperCase();
    var table = document.getElementById('resultTable');
    var tr = table.getElementsByTagName('tr');
    for (var i = 1; i < tr.length; i++) {{
        var td = tr[i].getElementsByTagName('td');
        var found = false;
        for (var j = 0; j < td.length; j++) {{
            if (td[j] && td[j].textContent.toUpperCase().indexOf(filter) > -1) {{
                found = true; break;
            }}
        }}
        tr[i].style.display = found ? '' : 'none';
    }}
}}
</script>

</body>
</html>'''

    def _status_class(self, status):
        if status is None:
            return 'none'
        if 200 <= status < 300:
            return '2xx'
        if 300 <= status < 400:
            return '3xx'
        if 400 <= status < 500:
            return '4xx'
        return '5xx'

    def _escape(self, text):
        if not text:
            return ''
        return text.replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;').replace('"', '&quot;').replace("'", '&#39;')
