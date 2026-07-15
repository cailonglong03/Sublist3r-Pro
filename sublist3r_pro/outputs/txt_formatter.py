from typing import List, Optional
from ..models import SubdomainResult
from .base import BaseFormatter


class TxtFormatter(BaseFormatter):
    """Plain text format - one subdomain per line, compatible with original."""

    def format(
        self,
        results: List[SubdomainResult],
        domain: str,
        scan_metadata: Optional[dict] = None,
    ) -> str:
        lines = [r.subdomain for r in results]
        return '\n'.join(lines) + ('\n' if lines else '')
