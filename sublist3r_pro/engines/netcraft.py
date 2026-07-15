import re
import hashlib
import urllib.parse
from .base import enumratorBaseThreaded
from . import register


class NetcraftEnum(enumratorBaseThreaded):
    def __init__(self, domain, subdomains_queue=None, verbose=False):
        super().__init__(domain, subdomains_queue, verbose)
        self.base_url = 'https://searchdns.netcraft.com/?restriction=site+ends+with&host={domain}'
        self.engine_name = 'Netcraft'

    def extract_domains(self, resp):
        links_list = []
        link_regx = re.compile(r'<a class="results-table__host"[^>]*>(.*?)</a>')
        try:
            links = link_regx.findall(resp.text)
            for link in links:
                link = re.sub(r'<[^>]*>', '', link)
                link = re.sub(r'^https?://', '', link.lower()).strip().split('/')[0]
                if self.domain in link and link not in links_list and link:
                    links_list.append(link)
        except Exception:
            pass
        return links_list

    def generate_query(self):
        return self.base_url.format(domain=self.domain)

    def get_page(self, page_no):
        return self.base_url.format(domain=self.domain)

    def enumerate(self):
        self.subdomains = []
        resp = self.send_req(self.generate_query())
        if resp is None:
            return self.subdomains

        # Handle Netcraft's anti-bot cookie trick
        cookies = resp.cookies
        for cookie in cookies:
            if cookie.name.startswith('netcraft_js_verification'):
                # Build the verification challenge response
                challenge = cookie.value
                response = hashlib.sha1(challenge.encode()).hexdigest()
                self.session.cookies.set(cookie.name, response)

        # Retry with solved challenge
        resp = self.send_req(self.generate_query())
        if resp is None:
            return self.subdomains

        links = self.extract_domains(resp)
        for link in links:
            if link not in [r.subdomain for r in self.subdomains]:
                from ..models import SubdomainResult
                result = SubdomainResult(
                    subdomain=link.strip(),
                    domain=self.domain,
                    source_engines=[self.engine_name],
                )
                self.subdomains.append(result)
                if self.verbose:
                    self.print_(f"[{self.engine_name}] {link}")

        # Handle pagination
        next_page_re = re.compile(r'<a[^>]*class="next"[^>]*href="([^"]+)"')
        next_pages = next_page_re.findall(resp.text)
        while next_pages:
            next_url = urllib.parse.urljoin('https://searchdns.netcraft.com/', next_pages[0])
            resp = self.send_req(next_url)
            if resp is None:
                break
            links = self.extract_domains(resp)
            for link in links:
                if link not in [r.subdomain for r in self.subdomains]:
                    from ..models import SubdomainResult
                    result = SubdomainResult(
                        subdomain=link.strip(),
                        domain=self.domain,
                        source_engines=[self.engine_name],
                    )
                    self.subdomains.append(result)
                    if self.verbose:
                        self.print_(f"[{self.engine_name}] {link}")
            next_pages = next_page_re.findall(resp.text)

        return self.subdomains


register('netcraft', NetcraftEnum)
