
from __future__ import annotations

import re
import unicodedata
from typing import Any

_PUNCTUATION_RE = re.compile(
    r"[·・、,，.。!！?？~～\-—–‐_＿:：;；'\"’‘“”()（）\[\]【】{}｛｝<>《》|/\\+*=&^%$#@`]+"
)
_WHITESPACE_RE = re.compile(r"\s+")

def normalize_title(value: Any) -> str:
    if value is None:
        return ""
    text = unicodedata.normalize("NFKC", str(value)).casefold()
    text = _PUNCTUATION_RE.sub(" ", text)
    return _WHITESPACE_RE.sub(" ", text).strip()
