# Agreement by rating method · review guide for #58

Use the 1,135-pair first round from #70. The CLI verifies SHA-256 after normalizing line endings and removing an optional UTF-8 BOM. The original 756-pair file covers only 159 of the 240 assigned pairs. All 240 occur in both the 1,141 and 1,135 files. The sample excludes the revised queries.

Preserve the returned file privately. Work on a copy of the blank assignment, retaining its qid, doc_id, query, url and grade fields. Match by both identifiers. Require one row for every assigned pair. Record the following additional columns from the judge's own account.

| Field | Allowed values |
|---|---|
| method | `manual` for individually judged, `rule` for a propagated decision, `ai_reviewed` for an AI suggestion checked by a person, `ai_unread` for an unreviewed suggestion |
| status | `final` with a recorded grade of 0, 1 or 2, or `pending` with an empty grade |
| first_seen | Whether the judge had seen the first rating before deciding. Use `none`, `seen` or `unknown`. |
| ai_seen | Whether the judge had seen an AI grade before deciding. Use the same three values. |

Do not reconstruct row assignments from aggregate counts. A final status indicates a recorded decision for this analysis, including AI-only grades. It never authorizes a change to first-round qrels.

Run from the #59 checkout with the project environment, substituting the actual private paths.

```powershell
$env:PYTHONPATH = "src"
python -m lumen.eval.agreement_methods /path/to/w2_dev_first_round/qrels_dev.txt /path/to/returned_methods.tsv
```

Output is JSON with sample size, pending count, query count, raw agreement, unweighted Cohen's kappa, exposure counts and disagreement counts by query for each method and the combined sample. Pending pairs are excluded. A null kappa indicates no usable ratings or undefined expected agreement. Inspect the two exposure fields before interpreting any manual subset. Even manual ratings may reflect prior exposure. The combined statistic describes mixed methods. It cannot establish independent human agreement.

Measure before discussing disagreements. Keep original files and document-specific reasons. Reconcile an independently reviewed subset separately from any automated grades. Never treat an unchecked suggestion as the deciding vote. The existing full-sheet adjudication command requires a complete second round and should not be used to turn pending rows into zeros.

## W2 results before adjudication

Use the [original 240-row TSV](https://github.com/DoanQuocKien/LUMEN/issues/58#issuecomment-7886010943) saved privately with its header and tabs. The [reviewer’s account](https://github.com/DoanQuocKien/LUMEN/issues/58#issuecomment-7885910621) describes how the rows were grouped. Run from this checkout with PYTHONPATH set to src. Supply the first-round release from #70.

```powershell
python -m lumen.eval.agreement_methods /path/to/w2_dev_first_round/qrels_dev.txt /path/to/issue58.tsv --issue58
```

The importer joins doc_key to doc_id within each QID. It treats item numbers as text and excludes the three pending D016 placeholders (1.27, 1.30, 1.31). The reviewer reported deciding the hand grades before seeing first-round grades. Item 2.3 was disclosed afterwards. Grouping revealed the suggested AI grade, so the importer conservatively records AI exposure for hand and AI-screened items. Unspecified exposure stays unknown.

| Method | Scored | Pending | Matches | Differences | Unweighted κ |
|---|---:|---:|---:|---:|---:|
| Hand | 26 | 3 | 18 | 8 | 0.538 |
| Propagated rule | 23 | 0 | 21 | 2 | 0.635 |
| AI suggestion confirmed | 15 | 0 | 5 | 10 | −0.250 |
| AI zero retained without reading | 173 | 0 | 167 | 6 | 0.000 |
| Mixed, descriptive only | 237 | 3 | 211 | 26 | 0.703 |

The 173 retained zeros dominate raw agreement. With a constant second rating in that group, observed agreement equals chance agreement under the marginal model. Even the 26 hand ratings cover a small selected subset with possible exposure. No coefficient here measures fully independent human agreement.

## What changed after comparison

B adjudicated the 26 differences and three pending items with AI assistance, changing 14 first-round grades. D016 items 1.27, 1.29, 1.30 and 1.31 received 1 because the diagrams cover particular programs and cohorts. The 173-row follow-up overlapped the first pass on six pairs. Of the 167 remaining pairs, only D018 items 0.147 and 0.158 changed from 0 to 1. Item 0.153 stayed 0. The two passes covered 196 distinct pairs and changed 16 grades in total.

Use [#70](https://github.com/DoanQuocKien/LUMEN/pull/70) for the adjudicated release and change ledger. Keep the original worksheet, including pending status, and first-round qrels unchanged. The subsequent review does not retroactively create independent ratings.
