"""Abbreviation dictionary learned from the corpus, and query expansion. [W2-C]

A definition is "<words> (ABBR)" where the last len(ABBR) words start with the letters of ABBR
(diacritics folded), e.g. "bảo hiểm y tế (BHYT)". Learned from documents only, never from queries.
expand() appends the full phrase after a query token that is a known abbreviation, so every system
sees the same extended query.
"""
import re
from collections import Counter

from lumen.text.normalize import fold

_DEF = re.compile(r"((?:[^\W\d_]+\s+){1,7}[^\W\d_]+)\s*[\(\[]\s*([A-ZĐ][A-ZĐ0-9]{1,7})\s*[\)\]]")


def learn(docs, min_count: int = 2) -> dict[str, str]:
    """folded abbreviation -> most frequent expansion (lowercase), seen at least min_count times."""
    seen: dict[str, Counter] = {}
    for d in docs:
        text = " ".join([d.get("title") or "", d.get("body") or ""] + [a.get("text") or "" for a in d.get("attachments", [])])
        for m in _DEF.finditer(text):
            words, ab = m.group(1).split(), fold(m.group(2))
            if len(words) >= len(ab) and "".join(fold(w)[0] for w in words[-len(ab):]) == ab:
                seen.setdefault(ab, Counter())[" ".join(words[-len(ab):]).lower()] += 1
    return {ab: c.most_common(1)[0][0] for ab, c in seen.items() if sum(c.values()) >= min_count}


def expand(query: str, table: dict[str, str]) -> str:
    out = [query]
    for tok in query.split():
        full = table.get(fold(tok))
        if full and full not in query.lower():
            out.append(full)
    return " ".join(out)
