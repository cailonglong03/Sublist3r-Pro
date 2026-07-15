import json
import time
from typing import List, Optional
from ..models import SubdomainResult
from .base import BaseFormatter


class JsonFormatter(BaseFormatter):
    """JSON output with full structured data."""

    def format(
        self,
        results: List[SubdomainResult],
        domain: str,
        scan_metadata: Optional[dict] = None,
    ) -> str:
        if scan_metadata is None:
            scan_metadata = {}

        output = {
            '_meta': {
                'domain': domain,
                'timestamp': time.strftime("%Y-%m-%d %H:%M:%S"),
                'tool': 'Sublist3r-Pro',
                'total': scan_metadata.get('total', len(results)),
                'alive': scan_metadata.get('alive', 0),
                'behind_cdn': scan_metadata.get('cdn', 0),
                'duration_seconds': scan_metadata.get('elapsed', 0),
                'tool_version': scan_metadata.get('tool_version', ''),
            },
            'results': [
                {
                    'subdomain': r.subdomain,
                    'domain': r.domain,
                    'source_engines': r.source_engines,
                    'ip_addresses': r.ip_addresses,
                    'http_status': r.http_status,
                    'content_length': r.content_length,
                    'page_title': r.page_title,
                    'cdn_name': r.cdn_name,
                    'cname': r.cname,
                    'takeover_vulnerable': r.takeover_vulnerable,
                    'is_alive': r.is_alive(),
                }
                for r in results
            ],
        }

        return json.dumps(output, indent=2, ensure_ascii=False)
