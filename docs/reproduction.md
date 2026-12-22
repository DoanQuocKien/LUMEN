# Reproducing the evaluation

Run these commands in PowerShell from the repository root after [setup](../README.md#setup). Use a separate checkout for historical runs. Some commands overwrite published tables and figures. Save the commit, configuration, dependency versions, run files and input hashes alongside any new results. Keep raw posts, caches and private grades outside Git.

## Choose the experiment

| Experiment | Required inputs | Population |
|---|---|---|
| Standard Cranfield | Public collection and BGE-M3 weights for S4 | 225 English queries |
| UIT W2 revised development set | Original and revised rankings, queries and URL-path judgments | 50 queries including D040_v2 and D048_v3, 1,135 judgments |
| UIT rebuilt corpus | OCR-enriched documents, duplicate map and mapped judgments | 39 dev queries with known positives in the published comparison |

The UIT snapshots both contain 857 posts. Their document IDs, attachment text, deduplication and judging coverage differ. An unmatched ID counts as an unjudged hit, so check the IDs before interpreting scores. Do not use the difference between these experiments to estimate the effect of OCR.

## 1. Check the installation

```powershell
python -m pytest -q -rs
python -m pytest tests/test_eval_run.py tests/test_metrics.py tests/test_cranfield.py -q
```

The evaluation tests include a comparison with ranx. Check skipped tests. The OCR smoke test needs Tesseract with English data and the word-tokenization test needs PyVi. These tests do not download the complete Cranfield collection.

## 2. Standard Cranfield

```powershell
python scripts/load_cranfield.py
python scripts/evaluate_cranfield.py
```

The loader exports 1,400 documents, 225 queries and 1,837 judgments under `data/processed/cranfield/`. The first run requires network access unless the collection is already cached. The evaluator loads the standard collection and benchmarks S1 through S4. For cached model weights, use the following alternative after caching the dataset.

```powershell
python scripts/evaluate_cranfield.py --model-dir data/interim/bge-m3-5617a9f
```

Use the BGE-M3 revision recorded in [the published JSON](../experiments/results/w4_cranfield.json). The evaluator verifies the weights. Compare the [summary](../experiments/results/w4_cranfield.md) with the JSON means and 225 per-query records for each system. The Cranfield evaluator applies its own relevance convention. Keep the UIT judgments separate.

For the rubric, use each system's mean fields `ap` (MAP), `full_precision`, `full_recall` and `full_f1`. Each search requests 1,400 documents. The denominator for precision is `full_count`, the actual number returned for that query. Recall uses all known grade 1–4 documents. Average the per-query F1 values directly. The `positive_*` and `topK_*` fields describe supplementary selections.

## 3. Original UIT development runs

For fresh W2 rankings, supply the archived URL-path corpus at `data/processed/w2/docs.jsonl`. The command below stops if it is missing because the retrieval CLI can otherwise fall back to a listing. S4 requires the local model folder in this example. Use an empty output directory to keep new runs distinct from the four historical runs.

```powershell
$docs = "data/processed/w2/docs.jsonl"
$queries = "data/eval/queries_dev.tsv"
$model = "data/interim/bge-m3-5617a9f"
$out = "data/interim/repro-" + (Get-Date -Format yyyyMMdd-HHmmss)
if (!(Test-Path -PathType Leaf $docs)) { throw "Missing W2 corpus" }
foreach ($system in "S0","S1","S2","S4") {
    $extra = @()
    if ($system -eq "S4") {
        if (!(Test-Path -PathType Container $model)) { throw "Missing BGE-M3 snapshot" }
        $extra = @("--set", "dense.model=$model", "--set", "dense.batch_size=4")
    }
    python -m lumen.retrieve.systems --system $system --queries $queries -k 100 --set "paths.docs=$docs" --set "paths.runs=$out" @extra
    if ($LASTEXITCODE) { throw "Retrieval failed for $system" }
}
```

Each system writes a timestamped TREC file and a JSON sidecar. The following comparison uses the original 756 judgments from commit `77bb9f2`. It does not reproduce the expanded first-round results.

```powershell
$s2 = (Get-Item "$out/S2_*.trec").FullName
$s4 = (Get-Item "$out/S4_*.trec").FullName
python -m lumen.eval.run --queries $queries --qrels data/eval/qrels_dev.txt --run $s4 --baseline $s2
```

Read the overall and per-style rows. The CLI reports the bootstrap interval for the run mean and the two-sided paired randomization test for S4 minus S2 on nDCG@10. The interval for the paired difference is a separate calculation in the W4 report. Queries missing from the qrels are excluded. A judged query missing from the ranking scores zero.

## 4. Rebuild the revised W2 report

The [evaluation section](report_evaluation_section.md) and [case analysis](report_error_analysis.md) use the published first round that replaces D040 and D048. The report includes a historical comparison, so keep both input sets. Independent judges should receive only the blank assignment and instructions.

| Directory | Files | Purpose |
|---|---|---|
| `data/eval/` | `queries_dev.tsv`, `qrels_dev.txt` | Original 50 queries and 756 judgments |
| `data/interim/` | `dev_first.txt`, `{S0,S1,S2,S4}_w2_review.trec` | Original 1,141 judgments and fixed rankings |
| `data/interim/w2_dev/dev50/` | `queries_dev.tsv`, `qrels_dev.txt`, `{S0,S1,S2,S4}_dev50.trec` | Revised 50 queries, 1,135 judgments and matching rankings |

### Check the published first round

The [50 queries](../data/eval/w2_dev_first_round/queries_dev.tsv) and [1,135 judgments](../data/eval/w2_dev_first_round/qrels_dev.txt) are versioned separately from the original inputs. Run `python -m pytest tests/test_report_w4_eval.py` to verify the release without private data. The 43 AI-assisted replacement grades were approved by B. This is the first round, before independent adjudication. Judges should avoid the release until they have submitted their ratings.

### Rebuild the revised dev set locally

For the complete comparison, supply the original first round and four historical runs in the table, `data/interim/private/dev_supplement.tsv` and the private replacement bundle containing `graded.tsv`, `frozen/blind.sheet.tsv` and `frozen/{S0,S1,S2,S4}_v3.trec`. Keep all judging material private. Run in PowerShell at the W4 checkout with project and plotting dependencies. Choose a new output directory each time. Until #57 and #59 merge, pass their locations explicitly.

```powershell
./scripts/reproduce_w2_dev.ps1 -Python .venv/Scripts/python.exe -Out data/interim/w2_dev -ToolsRoot ../LUMEN-59 -RevisionFile ../LUMEN-57/docs/w2_dev_revisions.tsv -PoolRoot data/interim/private/replacements
```

After integration, the default tools and revision paths use this checkout. The script performs these checks.

1. Reconstruct the original 1,141 ratings from 756 plus 385. Verify the original queries, ratings and four runs against the [manifest](../scripts/w4_inputs.json).
2. Remove all 49 pairs for D040 and D048. Validate the new blind pool and 43 replacement ratings against the new questions. Keep the 1,092 other ratings. Check all 1,124 top-ten pairs and the 11 retained pairs.
3. Verify SHA-256 for all six revised files, normalizing CRLF to LF. Validate the ungraded 10-query, 240-pair template against 1,135 ratings. Regenerate the main dev report and plot. This step does not compute agreement.
4. To repeat retrieval for the two changed queries, add `-Retrieve` and choose another output directory. Supply the 857-post W2 corpus at `data/processed/w2/docs.jsonl`, the offline BGE-M3 5617a9f model at `data/interim/bge-m3-5617a9f` (or use `-Model`), and the retrieval dependencies. S0, S1, S2 and S4 use depth 100, pooling depth 10, seed 0 and dense batch size 4. The other 48 rankings stay frozen. Every document and rank must match. Scores may differ by one unit at the sixth decimal. The checked-in hashes always apply to the frozen inputs and rebuilt files, so a floating-point difference cannot silently change the published comparison.

### Regenerate only the report

The public checkout lacks the private files. The [manifest](../scripts/w4_inputs.json) pins each input by SHA-256 after normalizing CRLF to LF. Keep the original queries and qrels in place. The runs have a maximum depth of 100 and use the W2 lexical defaults and local BGE-M3 revision `5617a9f` with batch size 4 and maximum length 512. Use the saved runs to reproduce the exact comparison. OCR for D048_v3 is evidence for grading only.

```powershell
$env:PYTHONPATH = "src"
python scripts/report_w4_eval.py --dev-only
```

Use `--dev-dir data/interim/w2_dev/dev50` for a fresh build. The default command and `--dev-only` both validate the inputs and write `w4_dev_first_round.md` and `w4_dev_curves.png` under `experiments/results/`. The revised figures are S2 0.4683 and S4 0.4545 nDCG@10. S4 minus S2 is −0.0138 with a paired 95% bootstrap interval [−0.1122, +0.0863] and p = 0.78792. The original 1,141-judgment comparison remains in the table for context.

To check the revised rankings alone, use the matching query and qrels files together.

```powershell
$dev = "data/interim/w2_dev/dev50"
python -m lumen.eval.run --queries "$dev/queries_dev.tsv" --qrels "$dev/qrels_dev.txt" --run "$dev/S4_dev50.trec" --baseline "$dev/S2_dev50.trec"
```

For the title analysis, also supply the W2 corpus and the classifier and reviewed sheet from [PR #61](https://github.com/DoanQuocKien/LUMEN/pull/61). Run `python scripts/report_w4_eval.py --with-intent` to generate both reports, including `w3_intent_evaluation.md` and `w3_intent_confusion.png`. Title macro F1 measures classification. Evaluating the S7 boost requires a separate retrieval comparison.

### Adjudicated dev release for #60

Use the [matching queries and grades](../data/eval/w2_dev_adjudicated/) with the 857-post W2 corpus. The report command above also validates the 16-row change ledger, regenerates [adjudicated metrics](../experiments/results/w4_dev_adjudicated.md) and writes w4_dev_adjudicated.png. For new S7 runs, score both variants with the same files. Run from the repository root with PYTHONPATH set to src.

```powershell
$final = "data/eval/w2_dev_adjudicated"
python -m lumen.eval.run --queries "$final/queries_dev.tsv" --qrels "$final/qrels_dev.txt" --run intent_on.trec --baseline intent_off.trec
```

Keep w2_dev_first_round for agreement estimates. The first round and adjudicated release have identical query text and pair keys. The check in tests/test_report_w4_eval.py can verify both releases without the private rankings.

## 5. Rebuilt UIT corpus

Supply the matching `data/processed/docs.jsonl` and `data/processed/dup_map.json`. See [the coverage experiment](../experiments/results/w4_judged_coverage.md) for input fingerprints, URL mapping, duplicate handling, the 39-query filter and commands. For the term comparison run

```powershell
python -m lumen.eval.term_ablation --out data/interim/reproduction/term_ablation
```

Compare the output with [the published ablation](../experiments/results/w4_term_ablation.md). Incomplete judgments can move nDCG in either direction. The judged-only table is a sensitivity check.

All UIT commands above use development data. Keep candidate test questions out of tuning and evaluation until the team has approved eligibility, completed review and frozen the systems.
