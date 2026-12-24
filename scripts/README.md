# Pipeline scripts

## S7 dev runs and timings

Use the same W2 snapshot, query file and hardware for both variants. From a checkout with the adjudicated W2 release and the S7 code, run these commands from the repo root with the package installed. Check that the W2 corpus exists first.

```powershell
$dev = "data/eval/w2_dev_adjudicated"
$common = @("--system", "S7", "--queries", "$dev/queries_dev.tsv", "--set", "paths.docs=data/processed/w2/docs.jsonl", "--set", "paths.runs=data/interim/s7", "--set", "intent.min_margin=0.3", "-k", "100")
$off = (python -m lumen.retrieve.systems @common --tag off --set intent.w=0 | Select-Object -Last 1)
$on = (python -m lumen.retrieve.systems @common --tag on --set intent.w=0.1 | Select-Object -Last 1)
python scripts/evaluate_s7_ablation.py --off $off --on $on --off-ms ([IO.Path]::ChangeExtension($off,"ms.json")) --on-ms ([IO.Path]::ChangeExtension($on,"ms.json")) --out data/interim/s7/comparison
```

Each successful S7 run prints its TREC path last. The matching `.json` holds the settings and `.ms.json` maps every QID to elapsed milliseconds, including zero-hit queries. The timer includes optional abbreviation expansion and search, excluding model construction and output writes. The CLI does no warm-up. Keep timing conditions consistent. If a run file already exists, the whole new set uses a numbered suffix. Choose a fresh comparison directory for each report.

For tuning, use the queries and qrels from the same release. The default check rejects missing or extra QIDs. Use `--allow-partial` only for a deliberate dev subset, never for the paired W2 comparison.

## Pipeline stages

Run them in order. Each one is resumable and reads paths from `configs/default.yaml`.

| Script | Task | Output |
|---|---|---|
| `01_crawl_listing.py` | W1-A1 | `data/raw/posts_index.csv` |
| `02_crawl_posts.py` | W1-A2 | `data/raw/html/`, `data/raw/attachments/` |
| `03_parse.py` | W1-A3 | `data/interim/posts.jsonl` |
| `04_ocr.py` | W2-A1 | `data/interim/ocr/` |
| `05_build_corpus.py` | W2-A2/A3 | `data/processed/docs.jsonl`, `passages.jsonl` |
| `python -m lumen.retrieve.systems` | W2–W3 | `experiments/runs/*.trec` (indexes are built in memory) |
| `python -m lumen.eval.run` | W1-B2 | metrics table on screen |

## Standard Cranfield (#45)

From the repo root, install the loader dependency once and export the collection.

```sh
python -m pip install ir_datasets==0.5.11
python scripts/load_cranfield.py
```

The first run downloads [Cranfield](https://ir-datasets.com/cranfield.html).
Later runs reuse the provider cache. The shared Python entry point is
`from lumen.eval.cranfield import load_cranfield` followed by `data = load_cranfield()`.
Use `data.docs`, `data.queries` and `data.qrels` together to preserve the provider's IDs and grades.

The script writes `docs.jsonl`, `queries.tsv`, TREC `qrels.txt` and `manifest.json`
under `data/processed/cranfield/`. The verified export contains 1,400 documents,
225 queries and 1,837 judgments. Use the generated paths for retrieval, for example

```sh
python -m lumen.retrieve.systems --system S1 --queries data/processed/cranfield/queries.tsv --set paths.docs=data/processed/cranfield/docs.jsonl -k 1400
```

## W4-A1 evaluation

With the dependencies in `requirements.txt` installed, run
`python scripts/evaluate_cranfield.py` from the repo root. This uses the shared
loader directly and downloads the pinned BGE-M3 snapshot on first use.
For an offline run, cache Cranfield first and supply `--model-dir PATH` pointing
to the same model revision, including the PyTorch weights and tokenizer.

The command evaluates S1–S4 over all 225 queries. See
`experiments/results/w4_cranfield.md` for the protocol and macro averages and
`experiments/results/w4_cranfield.json` for per-query metrics and versions.

## Demo (W4-2)

```sh
streamlit run src/lumen/app/demo.py
```

Query box, ranked links with date, snippet with highlighted terms, a "from PDF" badge when the snippet comes from attachment text, and side-by-side systems (S0, S2, S5). Student IDs and names are masked. S5 loads bge-m3 on first use.

The demo reads `paths.docs`. To show the corpus behind the reported W2 results, set `LUMEN_DOCS` to that file first, for example `$env:LUMEN_DOCS="D:/CS419/docs.jsonl"` in PowerShell.

## Paired dev and blind evaluation

See [the evaluation commands and input formats](../docs/paired_and_blind_evaluation.md) for S7 intent ablation and mixed-source pooling, validation and scoring.
