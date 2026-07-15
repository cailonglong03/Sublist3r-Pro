from abc import ABC, abstractmethod
from typing import List, Optional

from ..models import SubdomainResult


class BaseFormatter(ABC):
    """Abstract base class for all output formatters."""

    @abstractmethod
    def format(
        self,
        results: List[SubdomainResult],
        domain: str,
        scan_metadata: Optional[dict] = None,
    ) -> str:
        """Format results as a string."""
        pass
