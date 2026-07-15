import time
from dataclasses import dataclass, field
from typing import List, Optional


@dataclass
class SubdomainResult:
    """Central data contract for the entire pipeline.

    Every phase (discovery, enrichment, formatting) reads and writes
    lists of this dataclass, keeping the pipeline decoupled.
    """
    subdomain: str
    domain: str
    source_engines: List[str] = field(default_factory=list)
    ip_addresses: List[str] = field(default_factory=list)
    http_status: Optional[int] = None
    content_length: Optional[int] = None
    page_title: Optional[str] = None
    cdn_name: Optional[str] = None
    cname: List[str] = field(default_factory=list)
    takeover_vulnerable: bool = False
    timestamp: str = field(default_factory=lambda: time.strftime("%Y-%m-%d %H:%M:%S"))

    def is_alive(self) -> bool:
        """Returns True if the subdomain resolved to an IP or returned HTTP."""
        return bool(self.ip_addresses) or self.http_status is not None

    def merge(self, other: 'SubdomainResult') -> 'SubdomainResult':
        """Merge another SubdomainResult into this one, combining sources."""
        for eng in other.source_engines:
            if eng not in self.source_engines:
                self.source_engines.append(eng)
        for ip in other.ip_addresses:
            if ip not in self.ip_addresses:
                self.ip_addresses.append(ip)
        for c in other.cname:
            if c not in self.cname:
                self.cname.append(c)
        if self.http_status is None:
            self.http_status = other.http_status
        if self.page_title is None:
            self.page_title = other.page_title
        if self.cdn_name is None:
            self.cdn_name = other.cdn_name
        if not self.takeover_vulnerable:
            self.takeover_vulnerable = other.takeover_vulnerable
        return self
