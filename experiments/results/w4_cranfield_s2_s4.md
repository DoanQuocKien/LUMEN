# W4 Cranfield: S1 / S2 / S4 (interim, #47)

Standard Cranfield via ir_datasets 0.5.11: 1,400 docs, 225 queries, 1,837 judgments; all queries averaged.
Relevant = grade >= 1 (binary). Tokenization: the same folded syllable tokenizer as the Vietnamese runs, stopwords off, no stemming. S2 = BM25F with title 3 / body 1; the Cranfield docs repeat the title inside the body, so title weight is effectively higher still. S4 = bge-m3 as used for the UIT corpus (multilingual, not tuned for English).

| system | map | p@5 | recall@10 | recall@100 | mrr@10 | MAP 95% CI |
|---|---|---|---|---|---|---|
| S1 | 0.2746 | 0.3058 | 0.3842 | 0.6966 | 0.4988 | [0.2470, 0.3037] |
| S2 | 0.2804 | 0.3138 | 0.3916 | 0.6985 | 0.5018 | [0.2525, 0.3094] |
| S4 | 0.2758 | 0.2782 | 0.3650 | 0.7173 | 0.5105 | [0.2461, 0.3067] |

S2 vs S4 MAP: diff +0.0046, paired randomization p = 0.6545; S2 better on 109 queries, S4 on 112.
nDCG is not reported: Cranfield grades run 1 (best) to 4 (weakest), so graded gain would invert the scale.
For the rubric, use the [S1–S4 evaluation](w4_cranfield.md) with MAP, precision, recall and F1 over complete returned lists. This interim comparison used a separate configuration.
