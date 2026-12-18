"""Use the dev qrels (URL-path ids) with the main corpus (hashed doc_ids), counting duplicate posts once.

The mapping and the duplicate collapsing are the ones in lumen.eval.term_ablation.
"""
import hashlib
import json
from pathlib import Path

from lumen.eval.term_ablation import canon_qrels, url_key


def load_dup(docs_path) -> dict:
    """dup_map.json next to docs.jsonl: duplicate doc_id -> kept doc_id."""
    return json.loads((Path(docs_path).parent / "dup_map.json").read_text(encoding="utf-8"))


def to_main_qrels(qrels: dict, docs: list, dup: dict) -> dict:
    """Rename URL-path ids to doc_ids; duplicates merge and keep the highest grade. Unknown ids are an error."""
    key2id = {url_key(d["url"]): d["doc_id"] for d in docs}
    mapped, missing = canon_qrels(qrels, key2id, dup)
    if missing:
        raise ValueError(f"{len(missing)} judged ids not in the corpus, e.g. {missing[:3]}")
    return mapped


def collapse_ids(ids, dup: dict) -> list:
    """Replace duplicates by the kept id, keeping the first occurrence of each, in order."""
    return list(dict.fromkeys(dup.get(d, d) for d in ids))


def judged_share(runs: dict, qrels: dict, qids, k: int = 10) -> float:
    """Mean share of the top k that has any judgment (unjudged documents count against it)."""
    return sum(sum(d in qrels.get(q, {}) for d in runs[q][:k]) / k for q in qids) / len(qids)


def sha16(path) -> str:
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()[:16]
