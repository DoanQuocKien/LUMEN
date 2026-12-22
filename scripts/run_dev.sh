#!/bin/sh
# W2 milestone: run S0..S5 on the dev queries and print one table (dev qrels only, never test).
# usage: sh scripts/run_dev.sh [PYTHON]   (PYTHONPATH=src is set here)
PY=${1:-python}
export PYTHONPATH=src
Q=data/eval/queries_dev.tsv
R=data/eval/qrels_dev.txt
for s in S0 S1 S2 S3 S4 S5; do
  f=$($PY -m lumen.retrieve.systems --system $s --queries $Q --tag dev | tail -1)
  echo "== $s ($f)"
  $PY -m lumen.eval.run --run "$f" --qrels $R --queries $Q | sed -n '1,2p;$p'
done
