# Reproducing the evaluation

Run these commands in PowerShell from the repository root after [setup](../README.md#setup). Use a separate checkout for historical runs. Some commands overwrite published tables and figures. Save the commit, configuration, dependency versions, run files and input hashes alongside any new results. Keep raw posts, caches and private grades outside Git.

## Choose the experiment

| Experiment | Required inputs | Population |
|---|---|---|
| Standard Cranfield | Public collection and BGE-M3 weights for S4 | 225 English queries |
| UIT W2 first round | Saved W2 rankings and URL-path judgments | All 50 dev queries |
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

## 3. UIT development runs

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

## 4. Rebuild the exact W2 report

Use the version of [PR #64](https://github.com/DoanQuocKien/LUMEN/pull/64) containing `scripts/w4_inputs.json`. Keep its original queries and 756 judgments. The first judge also needs the private 1,141-pair file `data/interim/dev_first.txt` and the four archived runs `{S0,S1,S2,S4}_w2_review.trec` in the same directory. Do not replace them with fresh rankings. Do not distribute first-round grades to the second judge.

```powershell
python scripts/report_w4_eval.py --dev-only
```

This checks the inputs and writes `w4_dev_first_round.md` and `w4_dev_curves.png` under `experiments/results/`. Expect S2 0.4486 and S4 0.4783 nDCG@10. The paired difference is +0.0296 with 95% bootstrap interval [−0.0786, +0.1433] and p = 0.62044. These are first-round dev results. They do not establish a winner.

For the title analysis, also supply the W2 corpus and the classifier and reviewed sheet from [PR #61](https://github.com/DoanQuocKien/LUMEN/pull/61). Run `python scripts/report_w4_eval.py --with-intent` to generate both reports, including `w3_intent_evaluation.md` and `w3_intent_confusion.png`. Title macro F1 measures classification. Evaluating the S7 boost requires a separate retrieval comparison.

## 5. Rebuilt UIT corpus

Supply the matching `data/processed/docs.jsonl` and `data/processed/dup_map.json`. See [the coverage experiment](../experiments/results/w4_judged_coverage.md) for input fingerprints, URL mapping, duplicate handling, the 39-query filter and commands. For the term comparison run

```powershell
python -m lumen.eval.term_ablation --out data/interim/reproduction/term_ablation
```

Compare the output with [the published ablation](../experiments/results/w4_term_ablation.md). Incomplete judgments can move nDCG in either direction. The judged-only table is a sensitivity check.

All UIT commands above use development data. Keep candidate test questions out of tuning and evaluation until the team has approved eligibility, completed review and frozen the systems.
