# tools.py
import json

_book_map = None

def _load(path="data/book_summaries.json"):
    global _book_map
    if _book_map is None:
        data = json.load(open(path, encoding="utf-8"))
        _book_map = {b["title"]: b["full_summary"] for b in data}
    return _book_map

def get_summary_by_title(title: str) -> str:
    m = _load()
    # case-insensitive exact match fallback
    if title in m: 
        return m[title]
    for k in m:
        if k.lower() == title.lower():
            return m[k]
    raise ValueError(f"Titlul nu a fost găsit: {title}")
