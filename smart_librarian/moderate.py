from __future__ import annotations
import re
from pathlib import Path
from typing import List

_BAD_WORDS: List[str] = []
_REGEX: re.Pattern | None = None

def _load_words(path: str | Path = None) -> List[str]:
    global _BAD_WORDS
    if _BAD_WORDS:
        return _BAD_WORDS
    root = Path(__file__).resolve().parents[1]
    f = Path(path) if path else root / "data" / "bad_words.txt"
    words: List[str] = []
    if f.exists():
        for line in f.read_text(encoding="utf-8").splitlines():
            line = line.strip().lower()
            if not line or line.startswith("#"):
                continue
            words.append(line)
    _BAD_WORDS = sorted(set(w for w in words if w))
    return _BAD_WORDS

def _compile_regex() -> re.Pattern:
    global _REGEX
    if _REGEX:
        return _REGEX
    words = [re.escape(w) for w in _load_words()]
    if not words:
        _REGEX = re.compile(r"$^")
        return _REGEX
    leet_map = {"a":"[a@]", "i":"[i1!]", "e":"[e3]", "o":"[o0]"}
    def leetify(token: str) -> str:
        return "".join(leet_map.get(ch, ch) for ch in token)
    patterns = [leetify(w) for w in words]
    _REGEX = re.compile(rf"(?i)\b(?:{'|'.join(patterns)})\b")
    return _REGEX

def is_inappropriate(text: str) -> bool:
    if not text:
        return False
    return bool(_compile_regex().search(text))

def safe_guard(_: str) -> str:
    return ("Îți pot oferi recomandări, dar mesajul tău conține termeni nepotriviți. "
            "Te rog reformulează fără limbaj ofensator și îți voi răspunde cu plăcere.")
