# Paired dev and blind evaluation

Run from the repository root with the project dependencies installed. PowerShell users can set `$env:PYTHONPATH="src"`. Use a new output directory for each command. Keep runs, worksheets and answer keys under the ignored `data/interim/` tree. All examples below use relative paths from the repository root.

## S7 on adjudicated W2 dev (#60)

Use the same 857-post URL-path snapshot, code revision, hardware, warm-up policy and retrieval settings. Export both runs at depth 100 with the same candidates for each query. Only intent weight changes from 0 to 0.1, with min_margin 0.3. The script checks the LF-normalized hashes of the 50 dev queries and 1,135 adjudicated grades in `data/eval/w2_dev_adjudicated/`.

Supply TREC files with their adjacent #61 configuration JSONs (e.g. `off.trec` and `off.json`). The comparison ignores tag and override history and compares the recorded effective settings. Verify corpus, revision, hardware and actual timing conditions separately. Supply two distinct JSON files of **elapsed milliseconds per QID**, for example `{"D001": 32.6, "D002": 19.2}` extended to every dev QID including D040_v2 and D048_v3. The retrieval CLI alone does not capture these timings.

```powershell
python scripts/evaluate_s7_ablation.py --off data/interim/s7/off.trec --on data/interim/s7/on.trec --off-ms data/interim/s7/off_ms.json --on-ms data/interim/s7/on_ms.json --out data/interim/s7/comparison
```

Read `report.md` and `styles.png`. Positive retrieval differences favor intent. Positive latency changes mean slower results. P95 uses nearest rank. Query changes are sorted from largest gain to largest loss. Only the overall paired nDCG@10 comparison is tested.

## Blind mixed-source evaluation (#56)

Use synthetic inputs for rehearsal. Only run the official evaluation after team approval and freeze. The CLI consumes existing runs and never invokes a retriever. Keep the frozen queries separate from the candidate sheet.

Prepare a JSON specification like the following. Replace example configurations with the full frozen settings, including commit and model versions. Order matters because the first system is the reference for paired comparisons.

```json
{
  "queries": "data/interim/frozen/queries.tsv",
  "docs": "data/interim/frozen/docs.jsonl",
  "passages": "data/interim/frozen/passages.jsonl",
  "systems": {
    "S0": {"run": "data/interim/frozen/S0.trec", "config": {"system": "S0"}, "empty": ["Q2"]},
    "S2": {"run": "data/interim/frozen/S2.trec", "config": {"system": "S2", "k1": 1.2}}
  }
}
```

- Query TSV requires qid, query, style and source. Optional group must match the source. AI-origin rows use AI or AI-prefixed tags such as AI-generated draft. Other groups are student post and human proposed.
- Docs JSONL requires doc_id, title and url. Optional duplicate_of points to the canonical post. Omit passages for post-only runs. Each passage has passage_id and doc_id.
- Use six-column TREC runs with unique contiguous ranks starting at one. Declare every genuine zero-result QID in that system's empty array. Otherwise missing queries fail validation.
- Keep files unchanged between stages. The manifest records settings, hashes, source counts and QIDs. Its checksum catches accidental edits.

```powershell
python scripts/blind_evaluation.py prepare data/interim/frozen/spec.json --out data/interim/judging
python scripts/blind_evaluation.py score data/interim/judging data/interim/returned.tsv --out data/interim/scored
```

Between commands, give each judge **only a copy of blind.tsv**. Keep the original, manifest and private_origin.tsv private. The pool includes ten distinct parent posts per system where available, shuffled per question. Inspect full posts and attachments. Preserve identifying columns and fill grade with 0, 1 or 2. Leave unresolved grades blank or pending. An optional status of pending blocks scoring even with a numeric placeholder. Use one reconciled row per pair in returned.tsv after independent review and adjudication. Do not concatenate multiple judges' sheets.

Scoring validates frozen inputs and the entire pool before writing qrels_test.txt, scores.json, audit.json and report.md. The report includes all QIDs, even those absent from every ranking. Use scores.json or the frozen query list to retain those QIDs in subsequent analysis because TREC qrels cannot encode an empty pool. Coverage denominators count returned posts. A pool without a direct answer does not establish that none exists in the corpus.
