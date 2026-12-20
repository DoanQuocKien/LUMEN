# W2 dev pool audit

## Current dev set · 50 queries, 1,135 first ratings

Use the two dev revisions from #57. D040_v2 (T) has 17 new judgments and D048_v3 (X) has 26. Remove 28 and 21 old pairs respectively from the 1,141-pair baseline. The 1,092 retained pairs and 43 new ones cover all 1,124 top-ten pairs plus 11 previous pairs. B approved all 43 AI-assisted replacement grades unchanged for the first round on 2026-12-20. The independent sample covers ten other queries. OCR covered 12 distinct PDFs across four posts for D048_v3. No scan remains pending.

| System | Original 1,141 nDCG@10 | Revised 1,135 nDCG@10 |
|---|---:|---:|
| S0 | 0.0971 | 0.0971 |
| S1 | 0.3585 | 0.3785 |
| S2 | 0.4486 | 0.4683 |
| S4 | 0.4783 | 0.4545 |

The paired randomization test for S4 versus S2 on the revised set gives p = 0.78792. [Prepare the independent review](#independent-review) with the revised qrels.

## Historical scores on the original 756 judgments

W2 snapshot (857 posts), 50 queries. Provisional scores use the original 756 judgments. Missing judgments currently count as non-relevant, which can bias the comparison against S4. Recompute after adjudication.
Original top-10 union: 1130 pairs. Retain 11 earlier pairs outside that union and judge 385 additional pairs. Total after merging: 1141.

S0/S1/S2 use default settings. S4 uses the local BAAI/bge-m3 snapshot 5617a9f, batch size 4, max length 512. All runs have depth 100.

### S0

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

### S1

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

### S2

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

### S4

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

Use the versioned first-round release from the W4 report PR. If working in a separate checkout, set $first to the absolute path of its qrels file. The W4 reproduction guide covers reconstruction with the private inputs. The 1,141-pair historical merge is only an intermediate step.

```powershell
$env:PYTHONPATH = "src"
$private = "data/interim/private"
$first = "data/eval/w2_dev_first_round/qrels_dev.txt"
$second = "$private/dev_second_judge.tsv"
$sample = @("--queries", "10", "--pairs", "240", "--expected-total", "1135", "--template", "data/eval/dev_second_judge.tsv")
python -m lumen.eval.agreement $first @sample
```

The revised SHA-256 (LF) is `90c2904d7509af813cad111788b2c6cbcc7c7d8347fe99bc87b2d5871df3a143`. The 10 assigned queries are unchanged, so checking the blank sample alone cannot distinguish the versions. Keep the size guard in every command. Wait for 240 independent ratings before calculating agreement.

### After receiving the independent ratings

Preserve the returned sheet. Record the judge, date and any exposure to suggestions privately. The CLI verifies IDs, query text, URLs and ratings. It cannot verify independence. Never use AI-only suggestions as the human second round.

```powershell
python -m lumen.eval.agreement $first $second @sample --disagreements "$private/disagreements.tsv"
```

Record unweighted Cohen's kappa and the number of disagreements before discussion. Report kappa as undefined when expected agreement is one. Store this export privately because it contains both sets of grades. Copy it to `decisions.tsv` and fill only `final_grade` (0, 1 or 2) and `reason` after adjudication. If there are no disagreements, retain the header.

```powershell
python -m lumen.eval.agreement $first $second @sample --decisions "$private/decisions.tsv" --out "$private/qrels_dev_adjudicated.txt"
```

The command validates both original grades and requires one decision for every disputed pair. It preserves all other first-round grades. It refuses to overwrite existing outputs. Keep the historical files and the tracked blank assignment unchanged. This adjudicates the double-judged sample only. Any changes outside that sample, including D040_v2 or D048_v3, require a separate documented revision.

Title classification uses a separate sample and does not enter this agreement calculation. With the classifier and worksheet from [PR #61](https://github.com/DoanQuocKien/LUMEN/pull/61), run `python scripts/evaluate_intent.py data/processed/w2/docs.jsonl data/eval/intent_titles_review.tsv` after title review.
