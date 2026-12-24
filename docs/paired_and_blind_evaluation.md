# Paired dev and blind evaluation

Run from the repository root with the project dependencies installed. PowerShell users can set `$env:PYTHONPATH="src"`. Use a new output directory for each command. Keep runs, worksheets and answer keys under the ignored `data/interim/` tree. All examples below use relative paths from the repository root.

## S7 on adjudicated W2 dev (#60)

Use the same 857-post URL-path snapshot, code revision, hardware, warm-up policy and retrieval settings. Export both runs at depth 100 with the same candidates for each query. Only intent weight changes from 0 to 0.1, with min_margin 0.3. The script checks the LF-normalized hashes of the 50 dev queries and 1,135 adjudicated grades in `data/eval/w2_dev_adjudicated/`.

Follow the [S7 run commands](../scripts/README.md#s7-dev-runs-and-timings) to generate a TREC file, its adjacent configuration JSON and a `.ms.json` file of elapsed milliseconds per QID for each variant. Keep all 50 QIDs, including `D040_v2` and `D048_v3`. The comparison ignores tag and override history and compares the recorded effective settings. Verify corpus, revision, hardware and actual timing conditions separately. Substitute the generated filenames for the examples below.

```powershell
python scripts/evaluate_s7_ablation.py --off data/interim/s7/off.trec --on data/interim/s7/on.trec --off-ms data/interim/s7/off.ms.json --on-ms data/interim/s7/on.ms.json --out data/interim/s7/comparison
```

Read `report.md` and `styles.png`. Positive retrieval differences favor intent. Positive latency changes mean slower results. P95 uses nearest rank. Query changes are sorted from largest gain to largest loss. Only the overall paired nDCG@10 comparison is tested.

### Recorded W2 run on 2026-12-22

The [paired results](../experiments/results/w4_s7_intent/report.md) use commit `1329b8962ae905b8a90a9c439be318f2ef965b54`. The W2 snapshot precedes the OCR merge. Its 857 posts produce 7,401 passages. Use the same local weights in both commands and verify the following SHA-256 digests.

| Input | SHA-256 |
|---|---|
| W2 docs.jsonl | `2c22fdd0138e946c156bc4dc7bcd1acf981d64ab9e2f86faf0d04e8839b50f4b` |
| BAAI/bge-m3, pytorch_model.bin | `b5e0ce3470abf5ef3831aa1bd5553b486803e83251590ab7ff35a117cf6aad38` |
| BAAI/bge-reranker-v2-m3, model.safetensors at revision 953dc6f | `d9e3e081faff1eefb84019509b2f5558fd74c1a05a2c7db22f74174fcedb5286` |

BM25F and BGE-M3 each supply up to 100 posts to RRF (k = 60). S6 replaces the scores of the first 50 with cross-encoder scores (512 tokens, 1,500 characters, batch size 16). S7 normalizes this head and applies metadata weights of 0.10 for recency, 0.30 for sequence and 0.30 for academic year. The snapshot has no populated extracted metadata fields, so only post dates contribute (365-day half-life, reference date 2026-12-06). Ranks 51–100 retain their order. Abbreviation expansion is off.

Each variant ran in a separate process on an NVIDIA GeForce RTX 5050 Laptop GPU with PyTorch 2.8.0+cu128 and sentence-transformers 5.1.2. We set `OMP_NUM_THREADS=4` and `OPENBLAS_NUM_THREADS=1`. The OFF run built the passage cache and ON reused it. Both runs timed searches in file order without warm-up, excluding index and model construction, classifier training and output writes. Each QID has one observation per variant. Run order, initial GPU calls and machine load can affect the difference.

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
