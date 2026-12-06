"""W1-A3: parse cached post HTML -> data/interim/posts.jsonl (no network).

  python scripts/03_parse.py --config configs/default.yaml configs/daa.yaml --sample 20
Reads the crawler's listing CSV + cache (paths.listing_index, paths.raw_html) of every config.
"""
import argparse
import random

from _common import load_config, resolve

from lumen.corpus.posts import parse_cached_posts, write_posts

ap = argparse.ArgumentParser()
ap.add_argument("--config", nargs="+", default=["configs/default.yaml"])
ap.add_argument("--out", default="data/interim/posts.jsonl")
ap.add_argument("--missing-out", default="data/interim/posts_missing.txt", help="listed posts without a usable cache entry")
ap.add_argument("--strict", action="store_true", help="exit with an error if any listed post is missing from the cache")
ap.add_argument("--sample", type=int, default=0, help="print N random parsed posts to check by eye")
args = ap.parse_args()
allp, all_missing = [], []
for c in args.config:
    p = load_config(c)["paths"]
    posts, missing = parse_cached_posts(resolve(p.get("listing_index", "data/raw/posts_index.csv")), resolve(p["raw_html"]))
    print(f"{c}: parsed {len(posts)} posts ({len(missing)} listed but not fetched / non-200)")
    allp += posts
    all_missing += missing
write_posts(allp, resolve(args.out))
resolve(args.missing_out).parent.mkdir(parents=True, exist_ok=True)
resolve(args.missing_out).write_text("".join(u + "\n" for u in all_missing), encoding="utf-8")
print(f"{len(all_missing)} listed posts without cache -> {args.missing_out} (outside the crawl window or failed)")
if args.strict and all_missing:
    raise SystemExit(1)
empty = sum(1 for x in allp if len(x["body_text"]) < 20)
print(f"{len(allp)} posts -> {args.out}; (almost) empty body: {empty} (expected for PDF-only posts)")
for x in random.Random(0).sample(allp, min(args.sample, len(allp))):
    print("\n" + "=" * 70, f"\n{x['title']} | {x['date']} | {x['url']}\nattachments: {[a['name'] for a in x['attachments']]}"
          f"\nrelated: {len(x['related'])}\n{x['body_text'][:500]}")
