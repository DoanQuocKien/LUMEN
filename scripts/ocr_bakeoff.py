"""W1-A4 OCR bake-off. `sample` picks 15 scanned PDFs + 3 reference pages; `run` compares engines.

  python scripts/ocr_bakeoff.py sample
  (hand-transcribe the 3 files in data/interim/bakeoff/refs/)
  python scripts/ocr_bakeoff.py run --engines tesseract paddleocr vietocr
"""
import argparse
import json

from _common import load_config, resolve

from lumen.corpus.cache import lookup
from lumen.ocr.bakeoff import run_bakeoff, sample_scanned
from lumen.ocr.engines import make_engine

ap = argparse.ArgumentParser()
ap.add_argument("cmd", choices=["sample", "run"])
ap.add_argument("--engines", nargs="+", default=["tesseract"])
ap.add_argument("--n", type=int, default=15)
ap.add_argument("--config", nargs="+", default=["configs/default.yaml"], help="crawler configs whose caches hold the PDFs")
ap.add_argument("--posts", default="data/interim/posts.jsonl")
args = ap.parse_args()
cfg = load_config()
out = resolve(cfg["ocr"]["bakeoff_dir"])
if args.cmd == "sample":
    posts = [json.loads(ln) for ln in resolve(args.posts).read_text(encoding="utf-8").splitlines()]
    fetch_path = lookup([resolve(load_config(c)["paths"]["raw_html"]) for c in args.config])
    pdfs = {}
    for post in posts:
        for a in post["attachments"]:
            f = fetch_path(a["url"]) if a["ext"] == "pdf" else None
            if f is not None:
                pdfs[a["url"]] = (a["name"], f)
    r = sample_scanned(list(pdfs.values()), out, n_pdfs=args.n, min_chars=cfg["ocr"]["min_chars_per_page"])
    print(f"{r['n_scanned_found']} scanned PDFs found; sampled {len(r['items'])}. Transcribe the empty files in {out / 'refs'}")
else:
    items = json.loads((out / "sample.json").read_text(encoding="utf-8"))["items"]
    engines = {}
    for name in args.engines:
        try:
            engines[name] = make_engine(name, cfg["ocr"]["lang"])
        except Exception as e:
            print(f"skip {name}: {type(e).__name__}: {e}")
    for row in run_bakeoff(items, engines, out, cfg["ocr"]["dpi"]):
        print(row)
    print(f"-> {out / 'results.csv'}, summary.csv. Record the choice in docs/decisions.md")
