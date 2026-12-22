"""Dev check of the intent boost on S5: python scripts/intent_dev.py  (dev qrels only)."""
import csv
import json
import sys

import yaml

from lumen.classify.intent import IntentClassifier, intent_boost, weak_label
from lumen.eval.run import METRICS, mean, read_qrels
from lumen.retrieve.systems import build, load_docs, load_queries

cfg = yaml.safe_load(open("configs/default.yaml", encoding="utf-8"))
docs = load_docs(cfg)
label = {d["doc_id"]: weak_label(d["title"]) for d in docs}
clf = IntentClassifier([d["title"] for d in docs])
qrels = read_qrels("data/eval/qrels_dev.txt")
qs = [(i, q) for i, q in load_queries("data/eval/queries_dev.tsv") if i in qrels]
s5 = build("S5", docs, cfg)
base = {i: (q, s5(q, 100), *clf.predict(q)) for i, q in qs}
f = lambda r, qid: METRICS["ndcg@10"]([d for d, _ in r], qrels[qid])
print("S5 base", round(mean([f(r, i) for i, (q, r, l, m) in base.items()]), 4))
for w in (0.0005, 0.001, 0.002, 0.005):  # RRF scores are about 0.01-0.03 wide, so weights are small
    for mm in (0.0, 0.3, 0.6):
        s = mean([f(intent_boost(r, label, l, m, w=w, min_margin=mm), i) for i, (q, r, l, m) in base.items()])
        print(f"w={w} min_margin={mm}: {s:.4f}")
