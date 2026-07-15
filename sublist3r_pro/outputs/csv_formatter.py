import csv
import io
from typing import List, Optional
from ..models import SubdomainResult
from .base import BaseFormatter


class CsvFormatter(BaseFormatter):
    """CSV output with header row."""

    FIELDS = [
        'subdomain', 'domain', 'source_engines', 'ip_addresses',
        'http_status', 'content_length', 'page_title', 'cdn_name',
        'cname', 'takeover_vulnerable', 'is_alive',
    ]

    def format(
        self,
        results: List[SubdomainResult],
        domain: str,
        scan_metadata: Optional[dict] = None,
    ) -> str:
        output = io.StringIO()
        writer = csv.writer(output)
        writer.writerow(self.FIELDS)

        for r in results:
            writer.writerow([
                r.subdomain,
                r.domain,
                ';'.join(r.source_engines),
                ';'.join(r.ip_addresses),
                r.http_status if r.http_status else '',
                r.content_length if r.content_length else '',
                r.page_title or '',
                r.cdn_name or '',
                ';'.join(r.cname),
                'Yes' if r.takeover_vulnerable else 'No',
                'Yes' if r.is_alive() else 'No',
            ])

        return output.getvalue()
