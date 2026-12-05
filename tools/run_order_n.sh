#!/bin/bash
# Launch pointed types of order n with main cycle length k in [kmin..n], one process each.
# usage: run_order_n.sh <n> <kmin> <seconds> <solver> [timeout_secs]
# Partitions of n-k are written descending; the partition argument is "" when n-k=0.
N=$1; KMIN=$2; SECS=$3; SOLVER=$4; TMO=${5:-7500}
PY="/c/Users/Administrator/AppData/Local/Programs/Python/Python314/python.exe"
cd /e/oma/scratch
"$PY" -I -X utf8 - "$N" "$KMIN" << 'PYEOF' | tr -d '\r' > /e/oma/dl/types_${N}_ge${KMIN}.txt
import sys
def parts(n, mx):
    if n == 0:
        yield []
        return
    for L in range(min(n, mx), 0, -1):
        for rest in parts(n - L, L):
            yield [L] + rest
n, kmin = int(sys.argv[1]), int(sys.argv[2])
for k in range(n, kmin - 1, -1):
    for p in parts(n - k, n - k):
        print(k, ",".join(map(str, p)))
PYEOF
wc -l /e/oma/dl/types_${N}_ge${KMIN}.txt
while read -r k p; do
  [ -z "$k" ] && continue
  tag="${N}_k${k}_$(echo "$p" | tr ',' '-')"
  mkdir -p /e/oma/dl
  (timeout "$TMO" "$PY" -u -I -X utf8 e677_order_n.py "$N" "$k" "$p" "$SECS" "$SOLVER" > /e/oma/dl/o${N}_${tag}.log 2>&1 &)
done < /e/oma/dl/types_${N}_ge${KMIN}.txt
