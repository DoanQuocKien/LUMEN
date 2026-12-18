# W2 dev pool audit

W2 snapshot (857 posts), 50 queries. Provisional scores use the original 756 judgments. Missing judgments currently count as non-relevant, which can bias the comparison against S4. Recompute after adjudication.
Current top-10 union: 1130 pairs. Retain 11 earlier pairs outside that union and judge 385 additional pairs. Total after merging: 1141.

S0/S1/S2 use default settings. S4 uses the local BAAI/bge-m3 snapshot 5617a9f, batch size 4, max length 512. All runs have depth 100.

## S0

```
style    n    ndcg@10     mrr@10        p@5  recall@10 recall@100        map
ALL     50     0.1155     0.1455     0.0760     0.1315     0.1575     0.0871
K        8     0.1490     0.1804     0.1500     0.3174     0.4804     0.1290
Q       10     0.1666     0.2333     0.1200     0.1500     0.1500     0.1278
N       10     0.1000     0.1000     0.0200     0.1000     0.1000     0.1000
T        8     0.2393     0.3125     0.1500     0.1917     0.1917     0.1306
A        7     0.0000     0.0000     0.0000     0.0000     0.0000     0.0000
X        7     0.0000     0.0000     0.0000     0.0000     0.0000     0.0000
```
95% bootstrap CI for mean nDCG@10 [0.0537, 0.1852]. Empty rankings: 23/50.

## S1

```
style    n    ndcg@10     mrr@10        p@5  recall@10 recall@100        map
ALL     50     0.4208     0.4774     0.2800     0.5258     0.5930     0.3567
K        8     0.5562     0.7500     0.3750     0.6161     0.6875     0.5061
Q       10     0.5136     0.5558     0.3600     0.6500     0.7333     0.4175
N       10     0.4877     0.4560     0.2600     0.6467     0.8000     0.3692
T        8     0.6976     0.7188     0.4250     0.8750     0.8750     0.5621
A        7     0.1427     0.2857     0.2000     0.1991     0.2597     0.2033
X        7     0.0000     0.0000     0.0000     0.0000     0.0000     0.0000
```
95% bootstrap CI for mean nDCG@10 [0.3219, 0.5204]. Empty rankings: 0/50.
Paired randomization versus S0 on the same 50 queries, p = 0.0001.

## S2

```
style    n    ndcg@10     mrr@10        p@5  recall@10 recall@100        map
ALL     50     0.5281     0.5815     0.3120     0.6726     0.7800     0.4781
K        8     0.7104     0.7812     0.5250     0.8415     0.8750     0.6786
Q       10     0.4863     0.5851     0.2800     0.7262     1.0000     0.4577
N       10     0.5276     0.5226     0.2800     0.8067     0.9000     0.4364
T        8     0.6343     0.7188     0.3750     0.7188     0.8750     0.5185
A        7     0.7868     0.8571     0.4000     0.8312     0.8571     0.7693
X        7     0.0000     0.0000     0.0000     0.0000     0.0000     0.0000
```
95% bootstrap CI for mean nDCG@10 [0.4292, 0.6237]. Empty rankings: 0/50.
Paired randomization versus S1 on the same 50 queries, p = 0.0352.

## S4

```
style    n    ndcg@10     mrr@10        p@5  recall@10 recall@100        map
ALL     50     0.3629     0.3950     0.2240     0.4307     0.6660     0.3291
K        8     0.5828     0.5625     0.4250     0.6696     0.8750     0.5093
Q       10     0.4091     0.5125     0.2600     0.5762     1.0000     0.3767
N       10     0.0489     0.0292     0.0000     0.0933     0.3300     0.0363
T        8     0.4503     0.5417     0.3000     0.5000     0.8750     0.4112
A        7     0.7573     0.7857     0.4000     0.7835     0.8571     0.7084
X        7     0.0000     0.0000     0.0000     0.0000     0.0000     0.0000
```
95% bootstrap CI for mean nDCG@10 [0.2582, 0.4730]. Empty rankings: 0/50.
Paired randomization versus S2 on the same 50 queries, p = 0.0007.

## Independent review

The second judge receives only the blank sheet and judging guidelines. The first judge keeps the 385 reviewed supplementary ratings separate until the second sheet is returned. Preserve both original ratings and compute agreement before adjudication.

The first judge stores the 385-row supplement under the ignored path `data/interim/private/dev_supplement.tsv`. Keep the tracked 240-row worksheet blank. Save the returned sheet as `data/interim/private/dev_second_judge.tsv` and preserve the original ratings. Record whether the second judge saw any suggestions. AI proposals alone cannot establish human agreement.

Run the merge from the repository root using a fresh output path. Expect 1,141 distinct pairs. Run the agreement command only after all 240 second ratings are available for the ten selected queries.

```powershell
$env:PYTHONPATH = "src"
python scripts/merge_judgments.py data/eval/qrels_dev.txt data/interim/private/dev_supplement.tsv data/interim/dev_first_review.txt
python -m lumen.eval.agreement data/interim/dev_first_review.txt data/interim/private/dev_second_judge.tsv --queries 10
```

Resolve disagreements after recording unweighted kappa. Keep the archived first-round snapshot separate from adjudicated judgments and the historical 756-pair baseline. Report undefined kappa when expected agreement is one.

Title classification uses a separate sample and does not enter this agreement calculation. With the classifier and worksheet from [PR #61](https://github.com/DoanQuocKien/LUMEN/pull/61), run `python scripts/evaluate_intent.py data/processed/w2/docs.jsonl data/eval/intent_titles_review.tsv` after title review.
