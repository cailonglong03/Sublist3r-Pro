"""Engine registry: discovers all engine classes and registers them."""

from typing import Dict, Type, List

from .base import enumratorBaseThreaded

_engines: Dict[str, Type[enumratorBaseThreaded]] = {}


def register(name: str, cls: Type[enumratorBaseThreaded]):
    _engines[name] = cls


def get(name: str) -> Type[enumratorBaseThreaded]:
    return _engines[name]


def get_all() -> Dict[str, Type[enumratorBaseThreaded]]:
    return dict(_engines)


def get_by_names(names: List[str]) -> Dict[str, Type[enumratorBaseThreaded]]:
    result = {}
    for name in names:
        name = name.strip()
        if name in _engines:
            result[name] = _engines[name]
    return result


# Import and register all engines
from . import google
from . import yahoo
from . import bing
from . import baidu
from . import ask
from . import netcraft
from . import dnsdumpster
from . import virustotal
from . import threatcrowd
from . import crtsh
from . import passivedns
