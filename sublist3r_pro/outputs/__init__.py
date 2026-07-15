from .base import BaseFormatter
from .txt_formatter import TxtFormatter
from .json_formatter import JsonFormatter
from .csv_formatter import CsvFormatter
from .html_formatter import HtmlFormatter

_FORMATTERS = {
    'txt': TxtFormatter,
    'json': JsonFormatter,
    'csv': CsvFormatter,
    'html': HtmlFormatter,
}


def get_formatter(fmt: str) -> BaseFormatter:
    cls = _FORMATTERS.get(fmt.lower())
    if not cls:
        raise ValueError(f'Unknown format: {fmt}. Choose from: {", ".join(_FORMATTERS.keys())}')
    return cls()
