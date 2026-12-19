"""W4-A3 (Cranfield half): S1, S2, S4 on standard Cranfield, MAP / P@k / R@k per query, paired test S2 vs S4.

Usage: run S1, S2, S4 on data/processed/cranfield (see scripts/README.md), then
  PYTHONPATH=src python scripts/cranfield_s2_s4.py S1.trec S2.trec S4.trec
Interim: F1 and the two P/R/F1 conventions belong to #45 (metrics.py); this file reports what exists today.
Relevant = grade >= 1 (ir_datasets scale: 1 complete answer ... 4 minimal, -1 no interest).
"""
import sys
from pathlib import Path

from lumen.eval.run import mean, per_query, read_qrels, read_run
from lumen.eval.significance import bootstrap_ci, paired_randomization

qrels = read_qrels("data/processed/cranfield/qrels.txt")
names = ["S1", "S2", "S4"]
sc = {n: per_query(read_run(p), qrels) for n, p in zip(names, sys.argv[1:4])}
cols = ["map", "p@5", "recall@10", "recall@100", "mrr@10"]
L = ["# W4 Cranfield: S1 / S2 / S4 (interim, #47)", "",
     "Standard Cranfield via ir_datasets 0.5.11: 1,400 docs, 225 queries, 1,837 judgments; all queries averaged.",
     "Relevant = grade >= 1 (binary). Tokenization: the same folded syllable tokenizer as the Vietnamese runs, stopwords off, no stemming. S2 = BM25F with title 3 / body 1; the Cranfield docs repeat the title inside the body, so title weight is effectively higher still. S4 = bge-m3 as used for the UIT corpus (multilingual, not tuned for English).", "",
     "| system | " + " | ".join(cols) + " | MAP 95% CI |", "|---|" + "---|" * (len(cols) + 1)]
for n in names:
    m = [sc[n][q]["map"] for q in sc[n]]; lo, hi = bootstrap_ci(m)
    L.append(f"| {n} | " + " | ".join(f"{mean([v[c] for v in sc[n].values()]):.4f}" for c in cols) + f" | [{lo:.4f}, {hi:.4f}] |")
a = [sc["S2"][q]["map"] for q in sc["S2"]]; b = [sc["S4"][q]["map"] for q in sc["S2"]]
L += ["", f"S2 vs S4 MAP: diff {mean(a) - mean(b):+.4f}, paired randomization p = {paired_randomization(a, b):.4f}; S2 better on {sum(x > y for x, y in zip(a, b))} queries, S4 on {sum(y > x for x, y in zip(a, b))}.",
      "nDCG is not reported: Cranfield grades run 1 (best) to 4 (weakest), so graded gain would invert the scale.", "F1 and the two set conventions (score > 0, top-N) are pending in #45."]
Path("experiments/results/w4_cranfield_s2_s4.md").write_text("\n".join(L) + "\n", "utf-8")
print("\n".join(L))
