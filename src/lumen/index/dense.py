"""Passage encoding (bge-m3 / multilingual-e5) and exact cosine search, MaxP to posts (S4). [W2-C3]

A flat index is a matrix product: for a few thousand passages that is exact and needs no FAISS.
Passages are windows of `size` syllables over title, body and attachment text; a post scores as its
best passage (MaxP). Embeddings are cached on disk keyed by model and passage text, so reruns and
new queries cost nothing.
"""
import hashlib
import json
from pathlib import Path

import numpy as np

# e5 models expect these prefixes; bge-m3 needs none.
PREFIX = {"e5": ("query: ", "passage: ")}


def passages_of(doc: dict, size: int = 200, overlap: int = 30, title_prefix: bool = False) -> list[str]:
    """With title_prefix, every body/attachment window starts with the post title (context for the encoder)."""
    out = [doc["title"]] if doc.get("title") else []
    head = doc["title"] + ". " if title_prefix and doc.get("title") else ""
    for text in (doc.get("body"), doc.get("attachment")):
        toks = (text or "").split()
        step = max(1, size - overlap)
        for s in range(0, max(len(toks), 1), step):
            if toks[s:s + size]:
                out.append(head + " ".join(toks[s:s + size]))
            if s + size >= len(toks):
                break
    return out


class Dense:
    def __init__(self, docs, model: str = "BAAI/bge-m3", batch: int = 32, cache_dir="data/interim/dense",
                 size: int = 200, overlap: int = 30, encoder=None, max_len: int = 512, title_prefix: bool = False):
        self.model_name = model
        self.q_pre, self.p_pre = next((v for k, v in PREFIX.items() if k in model.lower()), ("", ""))
        self.enc = encoder or self._load(model, max_len)
        self.batch = batch
        self.ids, texts = [], []
        for d in docs:
            for p in passages_of(d, size, overlap, title_prefix):
                self.ids.append(d["doc_id"])
                texts.append(p)
        self.emb = self._embed(texts, Path(cache_dir), self.p_pre)

    @staticmethod
    def _load(model, max_len):
        from sentence_transformers import SentenceTransformer     # imported lazily: heavy, optional
        m = SentenceTransformer(model)
        m.max_seq_length = max_len
        return lambda texts, bs: m.encode(texts, batch_size=bs, normalize_embeddings=True,
                                          show_progress_bar=False)

    def _embed(self, texts, cache_dir: Path, prefix: str) -> np.ndarray:
        key = hashlib.sha1(json.dumps([self.model_name, prefix, texts], ensure_ascii=False).encode()).hexdigest()
        f = cache_dir / f"{key}.npy"
        if f.exists():
            return np.load(f)
        emb = np.asarray(self.enc([prefix + t for t in texts], self.batch), dtype=np.float32)
        cache_dir.mkdir(parents=True, exist_ok=True)
        np.save(f, emb)
        return emb

    def search(self, query: str, k: int = 100) -> list[tuple[str, float]]:
        q = np.asarray(self.enc([self.q_pre + query], 1), dtype=np.float32)[0]
        best: dict[str, float] = {}
        for doc, s in zip(self.ids, self.emb @ q):
            if s > best.get(doc, -2.0):
                best[doc] = float(s)
        return sorted(best.items(), key=lambda x: (-x[1], x[0]))[:k]
