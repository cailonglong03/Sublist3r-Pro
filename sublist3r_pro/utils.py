import re


def subdomain_sorting_key(hostname):
    """Sort subdomains by level, right-to-left (TLD first), www first."""
    parts = hostname.split('.')[::-1]
    return (','.join(parts).replace('www', '0'))


def validate_domain(domain):
    """Basic domain format validation. Returns True/False."""
    pattern = r'^([a-zA-Z0-9]([a-zA-Z0-9\-]{0,61}[a-zA-Z0-9])?\.)+[a-zA-Z]{2,}$'
    return bool(re.match(pattern, domain))


def extract_title(html_text):
    """Extract <title> content from HTML text."""
    if not html_text:
        return None
    match = re.search(r'<title[^>]*>(.*?)</title>', html_text, re.IGNORECASE | re.DOTALL)
    if match:
        title = match.group(1).strip()
        return title[:200] if title else None
    return None
