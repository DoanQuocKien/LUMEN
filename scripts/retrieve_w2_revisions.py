"""Regenerate the blind pool of both revised dev queries offline."""
import argparse
import hashlib
import os
from pathlib import Path

import yaml


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--revisions", type=Path, required=True)
    parser.add_argument("--docs", type=Path, required=True)
    parser.add_argument("--model", type=Path, required=True)
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    os.environ["HF_HUB_OFFLINE"] = "1"
    from lumen.eval import pool
    from lumen.retrieve.systems import build, load_docs, load_queries, write_trec

    queries = load_queries(args.revisions)
    if [qid for qid, _ in queries] != ["D040_v2", "D048_v3"]:
        parser.error("Expected D040_v2 followed by D048_v3")
    digest = hashlib.sha256(args.docs.read_bytes().replace(b"\r\n", b"\n")).hexdigest()
    if digest != "2c22fdd0138e946c156bc4dc7bcd1acf981d64ab9e2f86faf0d04e8839b50f4b":
        parser.error("Unexpected W2 corpus")
    if not args.model.is_dir():
        parser.error("Pass the local BGE-M3 snapshot 5617a9f")
    config = Path(__file__).resolve().parents[1] / "configs/default.yaml"
    cfg = yaml.safe_load(config.read_text(encoding="utf8"))
    cfg["paths"]["docs"] = str(args.docs)
    cfg["dense"].update(model=args.model.as_posix(), batch_size=4)
    docs = load_docs(cfg)
    args.out.mkdir(parents=True, exist_ok=False)
    files = []
    for system in ("S0", "S1", "S2", "S4"):
        path = args.out / f"{system}_v3.trec"
        files.append(str(path))
        search = build(system, docs, cfg)
        write_trec(path, {k: search(v, 100) for k, v in queries}, system + "_v3")
        print(system, "ready", flush=True)
    pool.main(["--runs", *files, "--queries", str(args.revisions), "--docs", str(args.docs),
               "--n", "10", "--out", str(args.out / "blind")])


if __name__ == "__main__":
    main()
