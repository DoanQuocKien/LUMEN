"""Topic / intent classifier: TF-IDF + LinearSVC (Ch6). [W3-B1]

Weak labels come from ordered keyword rules on the folded TITLE (first rule that matches wins; no match = 'khac').
A TF-IDF (word 1-2 grams) + LinearSVC model is trained on the weak labels of the titles and then applied to queries,
where the rules cannot be used directly (informal spelling, no accents are handled by `fold`). The same rules give
the doc label used by the boost, so the classifier's job is to map a query to the topic the rules would give its answer.

  weak_label(title) -> str           rules only
  IntentClassifier(titles).predict(query) -> (label, margin)
  intent_boost(ranked, doc_label, qlabel, margin, w=0.1, min_margin=0.3) -> re-ranked list
Evaluate against hand or qrels-derived labels, not against the weak labels the model was trained on.
"""
from __future__ import annotations

import re

from lumen.text.normalize import fold

# ordered: more specific topics first
RULES = [
    ("bhyt", r"\bbhyt\b|bao hiem y te|\bbhxh\b"),
    ("hoc_bong", r"hoc bong|\bhb\b|tro cap|ho tro chi phi"),
    ("hoc_phi", r"hoc phi|gia han hoc phi|mien giam|\bvay von\b|tin chap"),
    ("khen_thuong_ky_luat", r"giay khen|khen thuong|ky luat|\bdrl\b|diem ren luyen|sinh vien 5 tot|danh hieu"),
    ("tot_nghiep", r"tot nghiep|xet tn\b|bang tot nghiep|chung nhan tot nghiep|\bkltn\b|khoa luan"),
    ("thi_dang_ky", r"\bdkhp\b|dang ky hoc phan|lich thi|thi cuoi ky|thi giua ky|phuc khao|thoi khoa bieu|\btkb\b|hoc lai|hoc cai thien"),
    ("chuong_trinh", r"chuong trinh dao tao|\bctdt\b|cu nhan nganh|ky su nganh|chuan dau ra|khung chuong trinh|nganh dao tao"),
    ("quy_che", r"quy che|quy dinh|quy trinh|so tay|huong dan|bieu mau|mau don|\bmau\b|don xin"),
    ("hoat_dong", r"uit sports|hoi thao|cuoc thi|olympic|cau lac bo|\bclb\b|hoat dong|tuan le|ngay hoi|chay bo|phong ngua|lua dao|tinh nguyen|giai"),
]
_RULES = [(lab, re.compile(p)) for lab, p in RULES]
OTHER = "khac"


def weak_label(title: str) -> str:
    f = fold(title)
    for lab, rx in _RULES:
        if rx.search(f):
            return lab
    return OTHER


class IntentClassifier:
    def __init__(self, titles: list[str], C: float = 1.0):
        from sklearn.feature_extraction.text import TfidfVectorizer
        from sklearn.svm import LinearSVC

        y = [weak_label(t) for t in titles]
        self.vec = TfidfVectorizer(preprocessor=fold, ngram_range=(1, 2), sublinear_tf=True, min_df=1)
        self.svm = LinearSVC(C=C, class_weight="balanced", random_state=42).fit(self.vec.fit_transform(titles), y)

    def predict(self, query: str) -> tuple[str, float]:
        """(label, margin over the runner-up class): a small margin means the query is not clearly one topic."""
        s = self.svm.decision_function(self.vec.transform([query]))[0]
        if len(self.svm.classes_) == 2:
            return str(self.svm.classes_[int(s > 0)]), 2 * abs(float(s))
        order = s.argsort()[::-1]
        return str(self.svm.classes_[order[0]]), float(s[order[0]] - s[order[1]])


def intent_boost(ranked: list[tuple[str, float]], doc_label: dict[str, str], qlabel: str, margin: float,
                 w: float = 0.1, min_margin: float = 0.3) -> list[tuple[str, float]]:
    """Add w to docs whose topic equals the query's topic, when the classifier is confident and the topic is not 'khac'."""
    if qlabel == OTHER or margin < min_margin or not ranked:
        return list(ranked)
    out = [(d, s + (w if doc_label.get(d) == qlabel else 0.0)) for d, s in ranked]
    return sorted(out, key=lambda x: (-x[1], x[0]))
