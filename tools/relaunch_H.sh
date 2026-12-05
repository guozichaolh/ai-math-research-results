#!/bin/bash
# Relaunch (with the H encoding) every pointed type of order n whose original log has no RESULT line.
# usage: relaunch_H.sh <n> <seconds> <solver> [flags]
N=$1; SECS=$2; SOLVER=$3; FLAGS=${4:-H}
PY="/c/Users/Administrator/AppData/Local/Programs/Python/Python314/python.exe"
cd /e/oma/scratch
n=0
for f in /e/oma/dl/o${N}_${N}_k*.log; do
  [ -f "$f" ] || continue
  grep -q "^RESULT" "$f" && continue
  t=$(basename "$f" .log)          # o11_11_k6_3-1-1
  t=${t#o${N}_${N}_k}              # 6_3-1-1
  k=${t%%_*}
  p=${t#*_}
  tag=${p//-/-}
  (timeout $((SECS + 300)) "$PY" -u -I -X utf8 e677_order_n2.py "$N" "$k" "${p//-/,}" "$SECS" "$SOLVER" "$FLAGS" > /e/oma/dl/o${N}H_${N}_k${k}_${tag}.log 2>&1 &)
  n=$((n+1))
done
echo "relaunched $n types of order $N with flags $FLAGS"
