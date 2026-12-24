"""Cross-encoder reranking of the fused top-k (S6). [W3-C1]

Scores (query, doc text) pairs for the top `depth` of a first-stage list and re-sorts them; ranks
beyond `depth` keep their order below. depth=0 is a no-op (the list is returned unchanged); a negative
depth, or a scorer that returns the wrong number of scores, raises instead of dropping candidates.

Passage text: title, then the body, or the attachment text when the body is empty. Each field is stripped
before the choice (the run behind the dev S6 numbers stripped after it, so a whitespace-only body hid the
attachment; that only affected whitespace-only bodies). A body that is a short referral such as "See PDF" still
wins by default, as in that run; pass `short_body=N` to append the attachment when the body is under N characters.
Changing `short_body` changes scores, so rerun and report it as a separate variant.
"""
from __future__ import annotations

DEFAULTS = {"model": "BAAI/bge-reranker-v2-m3", "depth": 50, "max_len": 512, "chars": 1500, "short_body": 0}


def effective(cfg: dict) -> dict:
    """Settings S6 actually runs with: code defaults overridden by cfg['rerank']; stored in the run JSON."""
    return {**DEFAULTS, **(cfg.get("rerank") or {})}


def doc_passage(doc: dict, chars: int = 1500, short_body: int = 0) -> str:
    body, att = (doc.get("body") or "").strip(), (doc.get("attachment") or "").strip()
    text = body or att
    if body and att and len(body) < short_body:
        text = f"{body} {att}"
    return f"{doc.get('title', '')}. {text}"[:chars]


class Reranker:
    def __init__(self, docs, model: str = "BAAI/bge-reranker-v2-m3", depth: int = 50,
                 max_len: int = 512, chars: int = 1500, short_body: int = 0, scorer=None, half: bool = False):
        self.docs = {d["doc_id"]: d for d in docs}
        if depth < 0:
            raise ValueError(f"depth must be >= 0, got {depth}")
        self.depth, self.chars, self.short_body = depth, chars, short_body
        if scorer is None:  # scorer(list[(query, passage)]) -> list[float]; injectable for tests
            from sentence_transformers import CrossEncoder
            ce = CrossEncoder(model, max_length=max_len)
            if half and ce.model.device.type == "cuda":
                import torch
                ce.model.half()
                torch.cuda.empty_cache()   # hand back the full-precision copy, else it stays reserved
            scorer = lambda pairs: ce.predict(pairs, batch_size=16, show_progress_bar=False).tolist()
        self.scorer = scorer

    def rerank(self, query: str, ranked: list[tuple[str, float]]) -> list[tuple[str, float]]:
        head, tail = ranked[: self.depth], ranked[self.depth:]
        if not head:
            return list(ranked)
        s = self.scorer([(query, doc_passage(self.docs.get(d, {}), self.chars, self.short_body)) for d, _ in head])
        if len(s) != len(head):
            raise ValueError(f"scorer returned {len(s)} scores for {len(head)} candidates")
        out = sorted(((d, float(x)) for (d, _), x in zip(head, s)), key=lambda t: (-t[1], t[0]))
        floor = out[-1][1] - 1.0  # keep the tail below every reranked score
        return out + [(d, floor - i) for i, (d, _) in enumerate(tail)]
