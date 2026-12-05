#!/bin/bash
# Ledger reorganisation (15:45): replace the monolithic order-11 jobs by resumable cube workers, trim the rest.
export PATH="/usr/bin:/bin:/mingw/bin:$PATH"
S=/e/oma/scratch; PY="/c/Users/Administrator/AppData/Local/Programs/Python/Python314/python.exe"
J=/e/oma/jobs
cd $S
for j in o11_10_1 o11_11_ o11_6_3-2 o11_6_4-1 o11_6_5 o11_7_3-1 o11_7_4 o11_8_3 o11_9_1-1 o11_9_2 \
         extfix43_lingeling extfix43_maplechrono extfix43_minisat22 extfix41_cadical153 exist_12 \
         ls_exist_8_s2 ls_exist_8_s3 ls_exist_9_s2 ls_exist_10_s2 ls_exist_12_s2 ls_exist_13_s1; do
  bash jobs_remove.sh "$j" > /dev/null
done
rm -f $J/status/ls_exist_8_s1.done $J/status/ls_exist_10_s1.done $J/status/ls_exist_12_s1.done   # rerun with the fixed search

# ---- cube workers for the order-11 types ------------------------------------------------------------
# type spec: k|partition|cells
types="6|3,1,1|6,0;7,0;8,0
6|5|6,0;7,0;8,0
6|4,1|6,0;7,0;8,0
6|3,2|6,0;7,0;8,0
7|4|7,0;8,0;9,0
7|3,1|7,0;8,0;9,0
8|3|8,0;9,0;10,0
9|2|9,0;10,0;1,1
9|1,1|9,0;10,0;1,1
10|1|10,0;1,1;1,2
11||1,1;1,2;2,1"
W=8; LIMIT=900
echo "$types" | while IFS='|' read -r k p cells; do
  tag="o11_k${k}_$(echo "$p" | tr ',' '-')_${cells//;/-}"
  for ((w = 0; w < W; w++)); do
    [ "$w" -eq 0 ] || sleep 0.3
    bash jobs_add.sh "cube_${tag}_w${w}" 21600 "cd $S && '$PY' -u -I -X utf8 e677_cube.py 11 $k '$p' '$cells' $W $w $LIMIT | tee /e/oma/jobs/cubes/${tag}_w${w}.log" > /dev/null
  done
  echo "queued $tag ($W workers)"
done
echo 32 > $J/MAXPAR
bash jobs_status.sh | tail -1
