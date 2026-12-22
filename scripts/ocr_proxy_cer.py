"""W1-A4 supplement: automatic CER on PDFs that HAVE a text layer (render page -> OCR -> compare with the layer).

Text layers can differ from the rendered page (reading order, omissions), so read the median and use it only as a rough ranking; real scans need the hand-transcribed refs.
  python scripts/ocr_proxy_cer.py --engines tesseract --n 10
"""
import argparse
import json
import random
import time

import pymupdf

from _common import load_config, resolve

from lumen.corpus.cache import lookup
from lumen.ocr.bakeoff import cer, wer
from lumen.ocr.detect import analyze_pdf
from lumen.ocr.engines import make_engine, render_page

ap = argparse.ArgumentParser()
ap.add_argument("--config", nargs="+", default=["configs/default.yaml"])
ap.add_argument("--posts", default="data/interim/posts.jsonl")
ap.add_argument("--engines", nargs="+", default=["tesseract"])
ap.add_argument("--n", type=int, default=10)
args = ap.parse_args()
cfg = load_config()
fp = lookup([resolve(load_config(c)["paths"]["raw_html"]) for c in args.config])
cands = {}
for ln in resolve(args.posts).read_text(encoding="utf-8").splitlines():
    for a in json.loads(ln)["attachments"]:
        f = fp(a["url"]) if a["ext"] == "pdf" else None
        if f is not None and a["url"] not in cands and analyze_pdf(f)["route"] == "text":
            cands[a["url"]] = f
pick = random.Random(0).sample(sorted(cands.items()), min(args.n, len(cands)))
engines = {n: make_engine(n, cfg["ocr"]["lang"]) for n in args.engines}
res = {n: [] for n in engines}
for url, f in pick:
    with pymupdf.open(f) as doc:
        ref = doc[0].get_text()
        img = render_page(doc, 0, cfg["ocr"]["dpi"])
    for n, e in engines.items():
        t = time.perf_counter()
        text, conf = e.recognize(img)
        res[n].append((cer(ref, text), wer(ref, text), time.perf_counter() - t))
for n, r in res.items():
    k = len(r)
    med = lambda i: sorted(x[i] for x in r)[k // 2]  # noqa: E731 (text layers differ in order/omissions -> outliers; report the median too)
    print(f"{n}: pages={k} CER mean={sum(x[0] for x in r)/k:.4f} median={med(0):.4f} | WER mean={sum(x[1] for x in r)/k:.4f} "
          f"median={med(1):.4f} | s/page={sum(x[2] for x in r)/k:.2f}  per-page CER={[round(x[0], 3) for x in r]}")
