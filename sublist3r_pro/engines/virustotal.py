from .base import enumratorBase
from . import register


class Virustotal(enumratorBase):
    """VirusTotal API-based subdomain discovery."""

    def __init__(self, domain, subdomains_queue=None, verbose=False):
        super().__init__(domain, verbose=verbose)
        self.base_url = 'https://www.virustotal.com/ui/domains/{domain}/subdomains'
        self.engine_name = 'VirusTotal'

    def enumerate(self):
        self.subdomains = []
        url = self.base_url.format(domain=self.domain)
        headers = {
            'Accept': 'application/json',
        }

        while url:
            try:
                resp = self.session.get(
                    url,
                    headers=headers,
                    timeout=self.timeout,
                )
            except Exception:
                break

            if resp is None or resp.status_code != 200:
                break

            try:
                data = resp.json()
            except Exception:
                break

            # Extract subdomains from response
            subdomains_data = data.get('data', [])
            if not subdomains_data:
                break

            for item in subdomains_data:
                subdomain = item.get('id', '')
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

            # Handle pagination
            links = data.get('links', {})
            url = links.get('next', None)

        return self.subdomains


register('virustotal', Virustotal)
