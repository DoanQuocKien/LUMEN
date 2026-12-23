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

From the repo root, in PowerShell, with the Python that has `requirements.txt` installed:

```powershell
$env:LUMEN_DOCS="D:/CS419/docs.jsonl"; $env:HF_HUB_OFFLINE="1"; python -m streamlit run src/lumen/app/demo.py
```

The page puts two systems side by side for one query, S0 and S7 by default (S2 and S5 can be chosen). Each result has a link to the post, the date, a passage with the query words highlighted, a "Trích từ PDF" tag when the passage comes from an attachment, and the adjudicated W2 grade when the query is a dev query. Five buttons fill in dev queries. Student IDs and names are masked.

- `LUMEN_DOCS` names the corpus. Without it the demo reads `paths.docs`; the reported W2 results need the W2 snapshot. That file is not to be republished, so `.streamlit/config.toml` keeps the server on localhost.
- `HF_HUB_OFFLINE` uses the models already downloaded. Leave it out on the first run on a new machine.
- Open the page before presenting and wait for the two columns to stop loading: S7 loads bge-m3 and the reranker. On a corpus without cached embeddings the first load also encodes every passage.
- S7 needs a GPU to answer in seconds. Close other GPU programs first.
- Results are saved on disk per corpus, settings, system and query, and the page marks saved ones. Run the queries once in rehearsal and they show at once later, even without a GPU. `python -m streamlit cache clear` removes them; do that after changing the code of a system.
- The reranker runs in half precision here to save GPU memory (`rerank.half`, off everywhere else), so the order can differ slightly from the reported runs.

## Paired dev and blind evaluation

See [the evaluation commands and input formats](../docs/paired_and_blind_evaluation.md) for S7 intent ablation and mixed-source pooling, validation and scoring.
