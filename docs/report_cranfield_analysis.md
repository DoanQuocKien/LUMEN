# Standard Cranfield: when the ranking changes

We recomputed every reported mean from the 900 per-query records in [the pinned PR #55 result](https://github.com/DoanQuocKien/LUMEN/blob/3eccd62aaaa30bb8dd7664a85c4ebb8e809e9ab7/experiments/results/w4_cranfield.json). The analysis uses the existing rankings and scores from that experiment. It covers the standard Cranfield collection exported by ir_datasets 0.5.11: 1,400 documents, 225 queries and 1,837 judgments. Grades 1–4 count as relevant. Grade −1 and unjudged documents receive no credit.

## Ranking quality and the size of the returned set

| System | MAP | 11-point MAP | P@10 | R@10 | F1@10 | Mean count above zero | F1 above zero |
|---|---:|---:|---:|---:|---:|---:|---:|
| S1 BM25 | 0.274573 | 0.298426 | 0.2267 | 0.3842 | 0.2583 | 1366.31 | 0.01045 |
| S2 BM25F | 0.280406 | 0.304157 | 0.2293 | 0.3916 | 0.2622 | 1366.31 | 0.01045 |
| S3 LSI | 0.326249 | 0.351120 | 0.2551 | 0.4275 | 0.2896 | 1358.51 | 0.01050 |
| S4 BGE-M3 | 0.274680 | 0.293002 | 0.2160 | 0.3617 | 0.2461 | 1398.00 | 0.01016 |

MAP uses the full returned ranking and divides each query’s precision sum by all known relevant documents. The 11-point variant takes the maximum precision attained at or above each recall tenth, including zero and one. Precision, recall and F1 are computed separately for each query before averaging. The [source tables](https://github.com/DoanQuocKien/LUMEN/blob/3eccd62aaaa30bb8dd7664a85c4ebb8e809e9ab7/experiments/results/w4_cranfield.md) include cutoffs 20, 50 and 100.

S3 leads S2 by 0.0458 MAP. Across 225 queries it wins 145 AP comparisons, loses 75 and ties five. S3 also wins 139 against S4, loses 83 and ties three. The improvement spans many queries, although a mean cannot predict which model will work for a particular question. The 200-component representation could group co-occurring technical terms. These runs do not isolate that mechanism from weighting and preprocessing differences.

A positive score selects at least 1,358 documents on average for every model. S4 returns an average of 1,398 out of 1,400 with this threshold. Its recall reaches 0.9997 but precision falls to 0.0051. At ten hits S4 has recall 0.3617 and precision 0.2160. The threshold measures how broadly scores exceed zero, whereas the cutoff measures what fits on a short results page. A common numeric threshold has different meanings for lexical and cosine scores.

## Three contrasting queries

We chose the largest per-query AP advantage for each of S3 over S2, S4 over S2 and S2 over S4. These extremes illustrate ranking behavior. The averages above use every query.

| Query | S1 AP | S2 AP | S3 AP | S4 AP |
|---|---:|---:|---:|---:|
| 191 · panel flutter versus acoustic vibration | 0.33692 | 0.32958 | 0.80735 | 0.69914 |
| 4 · equilibrium assumptions in reacting gas flow | 0.60000 | 0.62500 | 0.62500 | 1.00000 |
| 14 · shock–sound wave interaction | 0.66667 | 0.66667 | 1.00000 | 0.04952 |

**191 — related terminology.** Of 13 judged positives, S3 retrieves eight in the first ten, S4 seven and S2 three. Document 914 discusses critical flutter conditions for supersonic panels. Document 915 describes a buckled plate in a supersonic stream. The vocabulary ranges from panels to plates. This gives a plausible reason to test latent representations on related terminology, although aggregate AP alone cannot identify the term responsible.

**4 — two complementary documents.** Document 236 addresses thermodynamic equilibrium in gas flow and document 166 covers chemically reacting mixtures. All systems find both in the top ten. Only S4 puts both in the first two positions, as shown by AP of one with two positives. The advantage here is ordering within an already successful result set.

**14 — a short technical phrase.** The relevant papers discuss shock-wave interaction with plane disturbances (64) and convection of vorticity through a shock wave (65). S3 places both first, and both lexical systems find them within ten. S4 retrieves neither within ten. Its nonzero AP shows that relevant evidence appears deeper in the ranking. This case motivates checking lexical candidates alongside semantic similarity for compact technical queries.

These observations apply to English title and abstract retrieval. The UIT corpus uses Vietnamese posts and attachments, different relevance thresholds and a shallower judgment pool. Compare models within each collection.
