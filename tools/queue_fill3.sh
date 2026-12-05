#!/bin/bash
# Queue the cube workers (CORRECTED encoding, 2026-12-05 16:47) for the order-11 types:
# the 10 types still open plus one already known UNSAT type (k6 3,1,1) as an end-to-end validation.
export PATH="/usr/bin:/bin:/mingw/bin:$PATH"
S=/e/oma/scratch; PY="/c/Users/Administrator/AppData/Local/Programs/Python/Python314/python.exe"
cd $S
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
W=8; LIMIT=600
echo "$types" | while IFS='|' read -r k p cells rest; do
  tag="o11_k${k}_$(echo "$p" | tr ',' '-')_${cells//;/-}"
  for ((w = 0; w < W; w++)); do
    bash jobs_add.sh "cube_${tag}_w${w}" 21600 "cd $S && '$PY' -u -I -X utf8 e677_cube.py 11 $k '$p' '$cells' $W $w $LIMIT | tee /e/oma/jobs/cubes/${tag}_w${w}.log" > /dev/null
  done
  echo "queued $tag"
done
bash jobs_status.sh | tail -1
