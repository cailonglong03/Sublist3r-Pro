from .base import enumratorBase
from . import register


class ThreatCrowd(enumratorBase):
    def __init__(self, domain, subdomains_queue=None, verbose=False):
        super().__init__(domain, verbose=verbose)
        self.base_url = 'https://www.threatcrowd.org/searchApi/v2/domain/report/?domain={domain}'
        self.engine_name = 'ThreatCrowd'

    def enumerate(self):
        self.subdomains = []
        url = self.base_url.format(domain=self.domain)
        headers = {'Accept': 'application/json'}

        try:
            resp = self.session.get(url, headers=headers, timeout=self.timeout)
        except Exception:
            return self.subdomains

        if resp is None or resp.status_code != 200:
            return self.subdomains

        try:
            data = resp.json()
        except Exception:
            return self.subdomains

        subdomains = data.get('subdomains', [])
        if not subdomains:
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


register('threatcrowd', ThreatCrowd)
