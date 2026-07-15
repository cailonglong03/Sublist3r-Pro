from .base import enumratorBase
from . import register


class PassiveDNS(enumratorBase):
    def __init__(self, domain, subdomains_queue=None, verbose=False):
        super().__init__(domain, verbose=verbose)
        self.base_url = 'https://api.sublist3r.com/search.php?domain={domain}'
        self.engine_name = 'PassiveDNS'

    def enumerate(self):
        self.subdomains = []
        url = self.base_url.format(domain=self.domain)

        try:
            resp = self.session.get(url, timeout=self.timeout)
        except Exception:
            return self.subdomains

        if resp is None or resp.status_code != 200:
            return self.subdomains

        try:
            subdomains = resp.json()
        except Exception:
            return self.subdomains

        if not isinstance(subdomains, list):
            return self.subdomains

        for subdomain in subdomains:
            if self.domain in subdomain:
                from ..models import SubdomainResult
                result = SubdomainResult(
                    subdomain=subdomain.strip(),
                    domain=self.domain,
                    source_engines=[self.engine_name],
                )
                self.subdomains.append(result)
                if self.verbose:
                    self.print_(f"[{self.engine_name}] {subdomain}")

        return self.subdomains


register('passivedns', PassiveDNS)
