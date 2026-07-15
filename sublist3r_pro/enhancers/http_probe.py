"""HTTP probing: GET request + status code + page title extraction."""

from concurrent.futures import ThreadPoolExecutor, as_completed
from typing import List

import requests

from ..models import SubdomainResult
from ..utils import extract_title

# Disable SSL warnings
import urllib3
urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

# Reusable session with timeout
_session = requests.Session()
_session.verify = False
_session.headers.update({
    'User-Agent': 'Mozilla/5.0 (X11; Linux x86_64; rv:109.0) Gecko/20100101 Firefox/115.0',
    'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8',
    'Accept-Language': 'en-US,en;q=0.5',
})


def _probe_single(result: SubdomainResult, timeout: int = 5) -> SubdomainResult:
    """Probe a single subdomain with HTTP GET."""
    for scheme in ['https://', 'http://']:
        url = scheme + result.subdomain
        try:
            resp = _session.get(url, timeout=timeout, allow_redirects=True)
            result.http_status = resp.status_code
            result.content_length = len(resp.content)
            title = extract_title(resp.text)
            if title:
                result.page_title = title
            break  # Success with HTTPS or HTTP
        except requests.exceptions.SSLError:
            if scheme == 'https://':
                continue  # Fall back to HTTP
        except Exception:
            if scheme == 'https://':
                continue  # Fall back to HTTP
            break  # Both failed

    return result


def probe_http(results: List[SubdomainResult], max_workers: int = 30) -> List[SubdomainResult]:
    """Probe all subdomains with HTTP GET in parallel."""
    if not results:
        return results

    with ThreadPoolExecutor(max_workers=max_workers) as executor:
        futures = {executor.submit(_probe_single, r): i for i, r in enumerate(results)}
        for future in as_completed(futures):
            idx = futures[future]
            try:
                results[idx] = future.result()
            except Exception:
                pass

    return results
