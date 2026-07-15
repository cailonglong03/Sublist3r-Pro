import re
from .base import enumratorBase
from . import register


class CrtSearch(enumratorBase):
    """Certificate Transparency log search via crt.sh."""

    def __init__(self, domain, subdomains_queue=None, verbose=False):
        super().__init__(domain, verbose=verbose)
        self.base_url = 'https://crt.sh/?q=%25.{domain}'
        self.engine_name = 'crt.sh'

    def enumerate(self):
        self.subdomains = []
        url = self.base_url.format(domain=self.domain)

        try:
            resp = self.session.get(url, timeout=self.timeout)
        except Exception:
            return self.subdomains

        if resp is None or resp.status_code != 200:
            return self.subdomains

        # Extract subdomains from HTML table
        link_regx = re.compile(r'<TD>(.*?)</TD>')
        links = link_regx.findall(resp.text)

        seen = set()
        for link in links:
            link = link.strip()
            if self.domain in link and link not in seen:
                seen.add(link)
                # Split by <BR> for multiple subdomains in one cell
                subdomains = link.split('<BR>')
                for sub in subdomains:
                    sub = sub.strip()
                    if self.domain in sub and sub not in [r.subdomain for r in self.subdomains]:
                        from ..models import SubdomainResult
                        result = SubdomainResult(
                            subdomain=sub.strip(),
                            domain=self.domain,
                            source_engines=[self.engine_name],
                        )
                        self.subdomains.append(result)
                        if self.verbose:
                            self.print_(f"[{self.engine_name}] {sub}")

        return self.subdomains


register('crtsh', CrtSearch)
