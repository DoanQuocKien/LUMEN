"""Positional inverted index: term -> doc -> sorted positions. Phrase and near/k queries. [W4-A4]

Positions are counted over title tokens followed by body tokens (one stream per doc, separated by a gap
so a phrase cannot span the two fields). Same tokenizer as the other indexes.
"""
from collections import defaultdict

from lumen.text.normalize import tokens

GAP = 1000   # position jump between fields: a phrase or near/k window never crosses it


class PositionalIndex:
    def __init__(self, docs, fields=("title", "body"), stop=False):
        self.ids = [d["doc_id"] for d in docs]
        self.stop = stop
        self.pos = defaultdict(dict)          # term -> {doc index: [positions]}
        for i, d in enumerate(docs):
            p = 0
            for f in fields:
                for t in tokens(d.get(f) or "", stop=stop):
                    self.pos[t].setdefault(i, []).append(p)
                    p += 1
                p += GAP

    def _terms(self, text):
        return tokens(text, stop=self.stop)

    def and_docs(self, query: str) -> list[str]:
        """Docs containing every query term anywhere (what a non-positional index can answer)."""
        ts = set(self._terms(query))
        if not ts or any(t not in self.pos for t in ts):
            return []
        sets = sorted((set(self.pos[t]) for t in ts), key=len)
        return sorted(self.ids[i] for i in set.intersection(*sets))

    def phrase(self, query: str) -> list[str]:
        """Docs containing the query terms as consecutive tokens, in order."""
        ts = self._terms(query)
        if not ts or any(t not in self.pos for t in ts):
            return []
        out = []
        for i in set.intersection(*(set(self.pos[t]) for t in ts)):
            starts = set(self.pos[ts[0]][i])
            for n, t in enumerate(ts[1:], 1):
                starts &= {p - n for p in self.pos[t][i]}
                if not starts:
                    break
            if starts:
                out.append(self.ids[i])
        return sorted(out)

    def near(self, query: str, k: int) -> list[str]:
        """Docs where all distinct query terms occur inside one window of k tokens (any order)."""
        ts = sorted(set(self._terms(query)))
        if not ts or any(t not in self.pos for t in ts):
            return []
        out = []
        for i in set.intersection(*(set(self.pos[t]) for t in ts)):
            ev = sorted((p, n) for n, t in enumerate(ts) for p in self.pos[t][i])
            have, lo = [0] * len(ts), 0
            for hi in range(len(ev)):
                have[ev[hi][1]] += 1
                while ev[hi][0] - ev[lo][0] >= k:
                    have[ev[lo][1]] -= 1
                    lo += 1
                if all(have):
                    out.append(self.ids[i])
                    break
        return sorted(out)
