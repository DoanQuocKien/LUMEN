"""TF-IDF + TruncatedSVD (LSI) retrieval (S3). [W2-C2]

Documents are title + body + attachment text, tokenized like every other index. Queries are projected
into the same k-dimensional space and ranked by cosine similarity. k is capped by the corpus size.
"""
import numpy as np
from sklearn.decomposition import TruncatedSVD
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.preprocessing import normalize

from lumen.text.normalize import tokens


def doc_text(d: dict, title_weight: int = 1, attachment: bool = True) -> str:
    """Title repeated title_weight times, then body, then (optionally) attachment text."""
    parts = [d.get("title") or ""] * title_weight + [d.get("body") or ""]
    return " ".join(parts + ([d.get("attachment") or ""] if attachment else []))


class LSI:
    def __init__(self, docs, k: int = 200, seed: int = 0, stop: bool = False, title_weight: int = 1,
                 attachment: bool = True):
        self.ids = [d["doc_id"] for d in docs]
        self.vec = TfidfVectorizer(tokenizer=lambda s: tokens(s, stop=stop), lowercase=False,
                                   token_pattern=None, sublinear_tf=True)
        x = self.vec.fit_transform(doc_text(d, title_weight, attachment) for d in docs)
        self.k = max(1, min(k, x.shape[0] - 1, x.shape[1] - 1))
        self.svd = TruncatedSVD(self.k, random_state=seed)      # seed fixes the randomized solver
        self.z = normalize(self.svd.fit_transform(x))

    def search(self, query: str, k: int = 100) -> list[tuple[str, float]]:
        q = self.vec.transform([query])
        if q.nnz == 0:
            return []                                           # no known term: nothing to rank
        s = self.z @ normalize(self.svd.transform(q))[0]
        order = sorted(np.argsort(-s)[:k], key=lambda i: (-s[i], self.ids[i]))
        return [(self.ids[i], float(s[i])) for i in order]
