#!/bin/bash
# Resumable job supervisor (runs OUTSIDE ZCode's tree: start it with start_supervisor.sh / detached.sh).
#  - scans /e/oma/jobs/queue.tsv  (name <TAB> timeout-seconds <TAB> bash command;  '#' comments)
#  - keeps at most MAXPAR unfinished jobs running; a job is finished iff status/<name>.done exists
#  - after a crash / reboot the same script simply relaunches everything that has no .done file
#  - sends the lease heartbeat every 7 minutes (touch /e/oma/jobs/STOP to make it exit)
export PATH="/usr/bin:/bin:/mingw/bin:/e/oma/bin:/c/Users/Administrator/.elan/bin:/c/Program Files/GitHub CLI:$PATH"
J=/e/oma/jobs; ID=EquationalTheories_677_255.Finite.Equation677_implies_Equation255
# concurrency: read from E:/oma/jobs/MAXPAR at every scan (default 26), so it can be tuned without a restart
MAXPAR=${MAXPAR:-26}
mkdir -p $J/status $J/logs
echo $$ > $J/supervisor.pid
echo "supervisor start pid=$$ $(date '+%F %T') maxpar=$MAXPAR" >> $J/supervisor.log

# The lease heartbeat is sent only while the switch file E:/oma/jobs/HEARTBEAT exists
# (remove it when the problem is released, so an idle supervisor never keeps a lease alive).
beat() { timeout 90 /e/oma/bin/oma beat $ID >> /e/oma/scratch/beat677.log 2>&1; echo "beat $(date +%T) rc=$?" >> /e/oma/dl/beat_status.log; }
[ -f $J/HEARTBEAT ] && beat; lastbeat=$(date +%s)

job_alive() {   # $1 = job name: the recorded pid must still be a live process started for THIS job
  local p; p=$(cat "$J/status/$1.pid" 2>/dev/null) || return 1
  [ -n "$p" ] && [ -r "/proc/$p/cmdline" ] && tr '\0' ' ' < "/proc/$p/cmdline" 2>/dev/null | grep -q "JOBNAME=$1;"
}

while true; do
  if [ -f $J/STOP ]; then echo "supervisor stop $(date '+%F %T')" >> $J/supervisor.log; rm -f $J/supervisor.pid; exit 0; fi
  now=$(date +%s)
  if [ -f $J/HEARTBEAT ] && [ $((now - lastbeat)) -ge 420 ]; then beat; lastbeat=$(date +%s); fi
  mp=$(cat $J/MAXPAR 2>/dev/null); [ -n \"$mp\" ] && MAXPAR=$mp
  running=0
  while IFS=$'\t' read -r name tmo cmd; do
    [ -z "$name" ] && continue
    case "$name" in \#*) continue;; esac
    [ -f "$J/status/$name.done" ] && continue
    if job_alive "$name"; then running=$((running+1)); continue; fi
    [ "$running" -ge "$MAXPAR" ] && continue
    (
      st=$(date +%s)
      timeout "$tmo" bash -c "JOBNAME=$name; $cmd" > "$J/logs/$name.log" 2>&1 &
      tp=$!; echo $tp > "$J/status/$name.pid"; wait $tp; rc=$?
      res=$(grep -m1 -E 'RESULT|VERIFY|COUNTERMODEL|^n=|FOUND' "$J/logs/$name.log" | cut -c1-220)
      echo "rc=$rc secs=$(( $(date +%s) - st )) $(date '+%F %T') :: $res" > "$J/status/$name.done"
      echo "done $name rc=$rc secs=$(( $(date +%s) - st )) $(date +%T) :: $res" >> $J/supervisor.log
    ) &
    echo "launch $name $(date +%T)" >> $J/supervisor.log
    running=$((running+1))
  done < <(grep -v '^#' $J/queue.tsv | grep -v '^[[:space:]]*$')
  sleep 30
done
