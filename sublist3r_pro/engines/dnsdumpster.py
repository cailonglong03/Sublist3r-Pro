import re
import threading
from concurrent.futures import ThreadPoolExecutor
from .base import enumratorBase
from . import register


class DNSdumpster(enumratorBase):
    """DNSdumpster uses threading within a single process (not multiprocessing)."""

    def __init__(self, domain, subdomains_queue=None, verbose=False):
        super().__init__(domain, verbose=verbose)
        self.base_url = 'https://dnsdumpster.com/'
        self.engine_name = 'DNSdumpster'
        self.lock = threading.Lock()
        self.semaphore = threading.BoundedSemaphore(value=20)

    def check_host(self, host):
        """Verify host via DNS A record lookup."""
        import socket
        try:
            socket.getaddrinfo(host, 80)
            return True
        except Exception:
            return False

    def enumerate(self):
        self.subdomains = []

        # Get CSRF token
        resp = self.send_req(self.base_url)
        if resp is None:
            return self.subdomains

        csrf_match = re.search(r'name="csrfmiddlewaretoken"\s+value="([^"]+)"', resp.text)
        csrf_token = csrf_match.group(1) if csrf_match else ''

        # Set cookies from response
        csrftoken_cookie = resp.cookies.get('csrftoken', '')

        # POST to get the dump
        data = {
            'csrfmiddlewaretoken': csrf_token,
            'targetip': self.domain,
            'user': 'free',
        }
        cookies = {'csrftoken': csrftoken_cookie}
        headers = {
            'Referer': self.base_url,
        }

        try:
            resp = self.session.post(
                self.base_url,
                data=data,
                cookies=cookies,
                headers=headers,
                timeout=self.timeout,
                verify=False,
            )
        except Exception:
            return self.subdomains

        if resp is None:
            return self.subdomains

        # Extract subdomains
        link_regx = re.compile(r'<td class="col-md-4">(.*?)</td>')
        links = link_regx.findall(resp.text)

        hosts = []
        for link in links:
            link = re.sub(r'<[^>]*>', '', link)
            link = re.sub(r'^https?://', '', link.lower()).strip().split('/')[0]
            if self.domain in link and link:
                hosts.append(link)

        # Verify hosts via DNS in parallel
        verified = []
        with ThreadPoolExecutor(max_workers=10) as executor:
            results = executor.map(self.check_host, hosts)
            for host, alive in zip(hosts, results):
                if alive:
                    verified.append(host)

        for host in verified:
            from ..models import SubdomainResult
            result = SubdomainResult(
                subdomain=host.strip(),
                domain=self.domain,
                source_engines=[self.engine_name],
            )
            self.subdomains.append(result)
            if self.verbose:
                self.print_(f"[{self.engine_name}] {host}")

        return self.subdomains


register('dnsdumpster', DNSdumpster)
