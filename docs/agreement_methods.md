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
