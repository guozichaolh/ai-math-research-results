#!/bin/bash
# Fill the ledger with every computation that was lost in the ZCode update (2026-12-05 ~14:55).  Idempotent.
export PATH="/usr/bin:/bin:/mingw/bin:$PATH"
S=/e/oma/scratch; PY="/c/Users/Administrator/AppData/Local/Programs/Python/Python314/python.exe"
cd $S
have() { [ -f /e/oma/jobs/status/$1.done ]; }

# ---- B. order-11 pointed types without a RESULT line (H encoding), 3 h each --------------------------
for f in /e/oma/dl/o11H_11_k*.log; do
  [ -f "$f" ] || continue
  grep -q "^RESULT" "$f" && continue
  t=$(basename "$f" .log); t=${t#o11H_11_k}; k=${t%%_*}; p=${t#*_}
  have "o11_$t" && continue
  bash jobs_add.sh "o11_$t" 10800 "cd $S && '$PY' -u -I -X utf8 e677_order_n2.py 11 $k '${p//-/,}' 10500 cadical195 H | tee /e/oma/dl/o11H_11_k${k}_${p}.log"
done

# ---- D. extension families: the decisive F7 x 5 instance (solver portfolio) ------------------------
for solv in cadical195 cadical153 glucose42 lingeling maplechrono minisat22; do
  have "extfix43_$solv" || bash jobs_add.sh "extfix43_$solv" 10800 "cd $S && '$PY' -u -I -X utf8 e677_ext_fixed.py 10500 $solv SB 43 | tee /e/oma/dl/extfix_$solv.log"
done
have extfix43_nosb || bash jobs_add.sh extfix43_nosb 10800 "cd $S && '$PY' -u -I -X utf8 e677_ext_fixed.py 10500 cadical195 NOSB 43 | tee /e/oma/dl/extfix_cadical195_nosb.log"
for solv in cadical195 cadical153 glucose42; do
  have "extfix41_$solv" || bash jobs_add.sh "extfix41_$solv" 10800 "cd $S && '$PY' -u -I -X utf8 e677_ext_fixed.py 10500 $solv SB 41 | tee /e/oma/dl/extfix41_$solv.log"
done
have extgsb31 || bash jobs_add.sh extgsb31 10800 "cd $S && '$PY' -u -I -X utf8 e677_extg_sb.py 31 5 -4 1 5 fail 10500 cadical195 0 SB | tee /e/oma/dl/extgsb_31_5_-4_1_x0.log"

# ---- C. right-affine class ---------------------------------------------------------------------------
for a in "5^2 fail" "3^3 fail" "2^4 nc" "17 nc"; do
  set -- $a; tag="$(echo $1 | tr '^' 'p')_$2"
  have "aff_$tag" || bash jobs_add.sh "aff_$tag" 10800 "cd $S && '$PY' -u -I -X utf8 e677_affine.py $1 $2 10500 cadical195 | tee /e/oma/dl/aff2_$tag.log"
done

# ---- E. existence of E677 magmas at orders 8, 10, 12 -------------------------------------------------
for n in 8 10 12; do
  have "exist_$n" || bash jobs_add.sh "exist_$n" 10800 "cd $S && '$PY' -u -I -X utf8 e677_exist.py $n 10500 | tee /e/oma/dl/exist_$n.log"
done
bash jobs_status.sh | tail -1
