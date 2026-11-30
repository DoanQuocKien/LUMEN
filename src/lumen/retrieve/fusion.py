"""Reciprocal rank fusion and weighted score fusion (S5). [W2-C4]"""


def rrf(runs, k: int = 60, weights=None, top: int = 100) -> list[tuple[str, float]]:
    """runs: ranked lists of (doc_id, score). score(d) = sum_i w_i / (k + rank_i(d)), rank from 1."""
    weights = weights or [1.0] * len(runs)
    if len(weights) != len(runs):
        raise ValueError("one weight per run")
    out: dict[str, float] = {}
    for w, run in zip(weights, runs):
        for rank, (d, _) in enumerate(run, 1):
            out[d] = out.get(d, 0.0) + w / (k + rank)
    return sorted(out.items(), key=lambda x: (-x[1], x[0]))[:top]


def weighted(runs, weights, top: int = 100) -> list[tuple[str, float]]:
    """Min-max normalize each run's scores to [0,1], then take the weighted sum (missing = 0)."""
    out: dict[str, float] = {}
    for w, run in zip(weights, runs):
        if not run:
            continue
        lo, hi = min(s for _, s in run), max(s for _, s in run)
        for d, s in run:
            out[d] = out.get(d, 0.0) + w * ((s - lo) / (hi - lo) if hi > lo else 1.0)
    return sorted(out.items(), key=lambda x: (-x[1], x[0]))[:top]
