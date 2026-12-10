"""Cross-encoder reranking of the fused top-k (S6). [W3-C1]

Scores (query, doc text) pairs for the top `depth` of a first-stage list and re-sorts them; ranks
beyond `depth` keep their order below. The doc text is the title plus the start of the body (and
attachment): a cross-encoder reads at most `max_len` tokens, so the title and lead carry the signal.
Not tuned or scored yet: it needs dev qrels (plan W3-C1).
"""
from __future__ import annotations


def doc_passage(doc: dict, chars: int = 1500) -> str:
    text = (doc.get("body") or doc.get("attachment") or "").strip()
    return f"{doc.get('title', '')}. {text}"[:chars]


class Reranker:
    def __init__(self, docs, model: str = "BAAI/bge-reranker-v2-m3", depth: int = 50,
                 max_len: int = 512, chars: int = 1500, scorer=None):
        self.docs = {d["doc_id"]: d for d in docs}
        self.depth, self.chars = depth, chars
        if scorer is None:  # scorer(list[(query, passage)]) -> list[float]; injectable for tests
            from sentence_transformers import CrossEncoder
            ce = CrossEncoder(model, max_length=max_len)
            scorer = lambda pairs: ce.predict(pairs, batch_size=16, show_progress_bar=False).tolist()
        self.scorer = scorer

    def rerank(self, query: str, ranked: list[tuple[str, float]]) -> list[tuple[str, float]]:
        head, tail = ranked[: self.depth], ranked[self.depth:]
        if not head:
            return []
        s = self.scorer([(query, doc_passage(self.docs.get(d, {}), self.chars)) for d, _ in head])
        out = sorted(((d, float(x)) for (d, _), x in zip(head, s)), key=lambda t: (-t[1], t[0]))
        floor = out[-1][1] - 1.0  # keep the tail below every reranked score
        return out + [(d, floor - i) for i, (d, _) in enumerate(tail)]
