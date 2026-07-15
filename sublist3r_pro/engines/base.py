"""Base classes for search engine enumerators."""

import re
import time
import requests
import multiprocessing
from abc import abstractmethod
from requests.packages.urllib3.exceptions import InsecureRequestWarning

from ..models import SubdomainResult

# Disable SSL warnings
requests.packages.urllib3.disable_warnings(InsecureRequestWarning)


class enumratorBase:
    """Abstract base class for all search engine enumerators."""

    def __init__(self, domain, subdomains=None, verbose=False):
        self.domain = domain
        self.subdomains = []
        self.verbose = verbose
        self.lock = multiprocessing.Lock()
        self.timeout = 25
        self.print_banner = False
        self.sleep_time = 1
        self.engine_name = ''
        self.session = requests.Session()
        self.session.verify = False
        self.session.headers.update({
            'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8',
            'Accept-Language': 'en-US,en;q=0.5',
            'User-Agent': 'Mozilla/5.0 (X11; Linux x86_64; rv:109.0) Gecko/20100101 Firefox/115.0',
        })

    def print_(self, text):
        """Safely print to stdout."""
        try:
            with self.lock:
                print(text)
        except Exception:
            pass

    def send_req(self, query_url, page_no=1):
        """Send HTTP request with retry logic."""
        url = self.get_page(page_no)
        if query_url:
            url = query_url

        try:
            resp = self.session.get(url, headers=self.get_headers(), timeout=self.timeout)
        except Exception:
            return None
        return resp

    def get_page(self, page_no):
        """Build the page URL. Override in subclasses if needed."""
        return self.base_url

    def get_headers(self):
        """Return headers for the request."""
        return {}

    @abstractmethod
    def extract_domains(self, resp):
        """Extract subdomains from response. Must be overridden."""
        pass

    def check_response_errors(self, resp):
        """Check for error indicators in response. Returns True if OK."""
        return True

    def should_sleep(self):
        """Whether to sleep between requests. Return seconds or 0."""
        return 0

    def generate_query(self):
        """Generate the search query. Override for custom query building."""
        return None

    def enumerate(self):
        """Main enumeration loop."""
        flag = True
        page_no = 1
        prev_links = []
        retries = 0

        while flag:
            query_url = self.generate_query()
            if self.should_sleep():
                time.sleep(self.should_sleep())

            resp = self.send_req(query_url, page_no)

            if resp is None:
                retries += 1
                if retries >= 3:
                    break
                continue

            if not self.check_response_errors(resp):
                break

            links = self.extract_domains(resp)
            if not links:
                break

            # Remove duplicates from current page
            links = list(set(links))
            new_links = [l for l in links if l not in prev_links]

            for link in new_links:
                if link not in [r.subdomain for r in self.subdomains]:
                    result = SubdomainResult(
                        subdomain=link.strip(),
                        domain=self.domain,
                        source_engines=[self.engine_name],
                    )
                    self.subdomains.append(result)
                    if self.verbose:
                        self.print_(f"[{self.engine_name}] {link}")

            if not new_links:
                break

            prev_links = links
            page_no += 1

            # Check max pages
            try:
                if page_no > self.MAX_PAGES:
                    break
            except AttributeError:
                pass

        return self.subdomains


class enumratorBaseThreaded(enumratorBase, multiprocessing.Process):
    """Threaded version that runs in a separate process."""

    def __init__(self, domain, subdomains_queue=None, verbose=False):
        enumratorBase.__init__(self, domain, verbose=verbose)
        multiprocessing.Process.__init__(self)
        self.subdomains_queue = subdomains_queue

    def run(self):
        """Collect results into the shared queue as "subdomain|engine" strings."""
        self.daemon = True
        results = self.enumerate()
        if self.subdomains_queue is not None:
            for r in results:
                self.subdomains_queue.append(f"{r.subdomain.strip()}|{r.engine_name}")
