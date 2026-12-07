
from __future__ import annotations

from typing import Any, Mapping

def command_info_present(info: Any) -> bool:
    if not info:
        return False
    if isinstance(info, Mapping):
        return any(item is not None for item in info.values())
    if isinstance(info, (list, tuple)):
        return any(item is not None for item in info)
    return True
