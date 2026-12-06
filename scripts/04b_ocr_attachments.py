"""W2-A finish: OCR image attachments (png/jpg) into the same cache as PDF pages. Resumable, never overwrites.

  python scripts/04b_ocr_attachments.py --config configs/default.yaml configs/daa.yaml
docx/xlsx need no OCR: scripts/05_build_corpus.py reads them directly.
"""
import argparse
import json

from _common import load_config, resolve

from lumen.corpus.cache import lookup
from lumen.ocr.attachments import IMAGE_EXT, ocr_image
from lumen.ocr.engines import make_engine

ap = argparse.ArgumentParser()
ap.add_argument("--config", nargs="+", default=["configs/default.yaml"])
ap.add_argument("--posts", default="data/interim/posts.jsonl")
args = ap.parse_args()
cfgs = [load_config(c) for c in args.config]
o = cfgs[0]["ocr"]
fetch_path = lookup([resolve(c["paths"]["raw_html"]) for c in cfgs])
engine = make_engine(o["engine"], o["lang"])
cache = resolve(cfgs[0]["paths"]["ocr_cache"])
seen, n = set(), 0
for ln in resolve(args.posts).read_text(encoding="utf-8").splitlines():
    for a in json.loads(ln)["attachments"]:
        if a["ext"] not in IMAGE_EXT or a["url"] in seen:
            continue
        seen.add(a["url"])
        f = fetch_path(a["url"])
        if f is None:
            continue
        n += 1
        r = ocr_image(f, engine, cache, o["lang"], o.get("low_conf", 60.0))
        print(f"[{n}] {a['url'].rsplit('/', 1)[-1]}: {r['status']}, {len(r['text'])} chars, conf={r['conf']}", flush=True)
