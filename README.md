# Sublist3r-Pro

Enhanced subdomain enumeration tool based on [Sublist3r](https://github.com/aboul3la/Sublist3r).

---

## Key Features

- **11 search engines**: Google, Yahoo, Bing, Baidu, Ask, Netcraft, DNSdumpster, VirusTotal, ThreatCrowd, crt.sh, PassiveDNS
- **DNS brute force** via subbrute module (129,000+ subdomain dictionary)
- **Rich output formats**: TXT, JSON, CSV, **HTML report** with visual summary
- **DNS resolution**: A/AAAA/CNAME record lookup
- **HTTP probing**: status code, content length, page title extraction
- **CDN/WAF detection**: identify Cloudflare, CloudFront, Akamai, Fastly, Alibaba Cloud, Tencent Cloud, etc.
- **Subdomain takeover detection**: CNAME analysis for 30+ cloud services

---

## Installation

### Requirements
- Python 3.6+
- pip

### Install dependencies
```bash
git clone https://github.com/your-username/Sublist3r-Pro.git
cd Sublist3r-Pro
pip install -r requirements.txt
```

### Install as command-line tool (optional)
```bash
pip install -e .
```
This makes the `sublist3r-pro` command available globally.

### Run without installation
```bash
python3 -m sublist3r_pro.cli -d example.com
```
Or with the module wrapper:
```bash
python3 -m sublist3r_pro -d example.com
```

---

## Usage Guide

### Basic usage

```bash
# Simple subdomain enumeration
sublist3r-pro -d example.com
```

Output: sorted list of subdomains printed to terminal.

```bash
# With DNS brute force (slower, more results)
sublist3r-pro -d example.com -b
```

```bash
# Verbose output (show results in real-time as engines find them)
sublist3r-pro -d example.com -v
```

---

### Output formats

#### TXT (default)
```bash
sublist3r-pro -d example.com -o result.txt
```
One subdomain per line, compatible with original Sublist3r.

#### JSON
```bash
sublist3r-pro -d example.com --json -o result.json
# Or:
sublist3r-pro -d example.com -f json -o result.json
```
Full structured output including:
- `_meta` — scan metadata (domain, timestamp, duration, stats)
- `results` — array of subdomains with all enrichment data

#### CSV
```bash
sublist3r-pro -d example.com -f csv -o result.csv
```
Columns: subdomain, domain, source_engines, ip_addresses, http_status, content_length, page_title, cdn_name, cname, takeover_vulnerable, is_alive.

#### HTML Report
```bash
sublist3r-pro -d example.com --html -o report.html
```
Self-contained single-file report with:
- Summary cards (total subdomains, alive count, CDN count, scan duration)
- Engine source breakdown with horizontal bar chart
- Full searchable results table with color-coded status badges
- CDN/WAF badges, takeover risk indicators

---

### Engine selection

By default, all 11 engines are used. To use specific engines only:

```bash
sublist3r-pro -d example.com -e google,bing,virustotal
```

Available engines: `google`, `yahoo`, `bing`, `baidu`, `ask`, `netcraft`, `dnsdumpster`, `virustotal`, `threatcrowd`, `crtsh`, `passivedns`

---

### Enrichment options

Enrichment adds DNS resolution, HTTP probing, CDN detection, and takeover checks to each found subdomain. It is enabled by default.

```bash
# Skip enrichment (faster — only discovery phase)
sublist3r-pro -d example.com --no-enrich
```

---

### Example workflows

```bash
# Full scan: all engines + brute force + enrichment + HTML report
sublist3r-pro -d example.com -b --html -o report.html

# Fast scan: specific engines, no brute force, no enrichment
sublist3r-pro -d example.com -e crtsh,virustotal --no-enrich

# JSON output for programmatic processing
sublist3r-pro -d example.com --json -o data.json

# CSV for spreadsheet analysis
sublist3r-pro -d example.com -b -f csv -o data.csv
```

---

## Understanding the Output

### Terminal output (verbose mode)
```
    Subdomain                             IP               Status   Title                          CDN
✓ mail.example.com                      93.184.216.34    200      "Mail Server"                  Cloudflare
✓ www.example.com                       93.184.216.35    200      "Example Domain"                -
➢ dev.example.com                       10.0.0.1        301      "Development Portal"            -
✗ api.example.com                       93.184.216.36    403      "Access Denied"                 -
? old.example.com                       -                -        -                              -
```

**Status icons:**
| Icon | Meaning |
|------|---------|
| ✓ | 2xx (success) |
| ➢ | 3xx (redirect) |
| ✗ | 4xx/5xx (client/server error) |
| ? | No HTTP response |

### JSON output structure
```json
{
  "_meta": {
    "domain": "example.com",
    "timestamp": "2026-07-15 14:30:00",
    "tool": "Sublist3r-Pro",
    "total": 142,
    "alive": 89,
    "behind_cdn": 12,
    "duration_seconds": 45.2,
    "tool_version": "1.1.0"
  },
  "results": [
    {
      "subdomain": "www.example.com",
      "domain": "example.com",
      "source_engines": ["Google", "VirusTotal"],
      "ip_addresses": ["93.184.216.34"],
      "http_status": 200,
      "content_length": 1256,
      "page_title": "Example Domain",
      "cdn_name": "Cloudflare",
      "cname": [],
      "takeover_vulnerable": false,
      "is_alive": true
    }
  ]
}
```

### Field descriptions
| Field | Type | Description |
|-------|------|-------------|
| `subdomain` | string | Full subdomain (e.g. www.example.com) |
| `source_engines` | list | Which engines/APIs found this subdomain |
| `ip_addresses` | list | Resolved IP addresses (A records) |
| `http_status` | int/null | HTTP status code from GET request |
| `content_length` | int/null | HTTP response body size |
| `page_title` | string/null | Extracted `<title>` tag content |
| `cdn_name` | string/null | CDN/WAF provider if detected |
| `cname` | list | CNAME records |
| `takeover_vulnerable` | bool | Whether subdomain may be vulnerable to takeover |
| `is_alive` | bool | Resolved to IP or responded to HTTP |

---

## Full CLI Options

```
usage: sublist3r-pro [-h] [-d DOMAIN] [-e ENGINES] [-b] [-f FORMAT]
                     [--json] [--html] [-o OUTPUT] [--no-enrich]
                     [-v] [-t THREADS] [--version]

Enhanced subdomain enumeration tool

optional arguments:
  -h, --help            Show this help message and exit
  -d, --domain          Target domain (e.g. example.com)
  -e, --engines         Comma-separated list of engines to use
  -b, --bruteforce      Enable subbrute brute force module
  -f, --format          Output format: txt, json, csv, html (default: txt)
  --json                Shortcut for --format json
  --html                Shortcut for --format html
  -o, --output          Save results to file
  --no-enrich           Skip enrichment (DNS resolve, HTTP probe, CDN detect)
  -v, --verbose         Verbose output
  -t, --threads         Number of threads (default: 10)
  --version             Show version and exit
```

---

## Python Module Usage

```python
from sublist3r_pro.core import run_pipeline

domain = 'example.com'
results = run_pipeline(
    domain=domain,
    engines=None,              # None = all engines
    enable_bruteforce=True,
    enable_enrich=True,
    verbose=True,
    threads=10,
)

print(f'Found {len(results)} subdomains')
for r in results:
    if r.is_alive():
        print(f'{r.subdomain} -> {", ".join(r.ip_addresses)} [{r.http_status}]')
```

---

## Credits

Based on [Sublist3r](https://github.com/aboul3la/Sublist3r) by Ahmed Aboul-Ela.

## Disclaimer

This tool is intended for authorized security testing and educational purposes only. Users are responsible for complying with applicable laws and regulations.
