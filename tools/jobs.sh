#!/bin/bash
# Job ledger helpers for the resumable supervisor (E:\oma\jobs).
#   jobs_add.sh <name> <timeout-seconds> "<bash command>"     add or replace a job
#   jobs_remove.sh <name>                                      remove a job (kill it if running)
#   jobs_rerun.sh <name>                                       forget the result of a finished job (it is relaunched)
#   jobs_status.sh [filter]                                    table of job states
export PATH="/usr/bin:/bin:/mingw/bin:$PATH"
J=/e/oma/jobs; mkdir -p $J/status $J/logs
job_alive() {   # $1 = job name
  local p; p=$(cat "$J/status/$1.pid" 2>/dev/null) || return 1
  [ -n "$p" ] && [ -r "/proc/$p/cmdline" ] && tr '\0' ' ' < "/proc/$p/cmdline" 2>/dev/null | grep -q "JOBNAME=$1;"
}
case "$1" in
  add)
    name="$2"; tmo="$3"; cmd="$4"
    pat="^$(printf '%s' "$name" | sed 's/[.[\*^$]/\\&/g')"$'\t'
    if [ -f $J/queue.tsv ]; then grep -v -P "$pat" $J/queue.tsv > $J/queue.tmp; mv $J/queue.tmp $J/queue.tsv; fi
    printf '%s\t%s\t%s\n' "$name" "$tmo" "$cmd" >> $J/queue.tsv
    echo "added $name";;
  remove)
    name="$2"
    if job_alive "$name"; then
      p=$(cat $J/status/$name.pid); pkill -P "$p" 2>/dev/null; kill "$p" 2>/dev/null
    fi
    pat="^$(printf '%s' "$name" | sed 's/[.[\*^$]/\\&/g')"$'\t'
    if [ -f $J/queue.tsv ]; then grep -v -P "$pat" $J/queue.tsv > $J/queue.tmp; mv $J/queue.tmp $J/queue.tsv; fi
    rm -f $J/status/$name.pid
    echo "removed $name";;
  rerun)
    rm -f $J/status/$2.done; echo "will rerun $2";;
  status)
    flt="$2"; done_n=0; run_n=0; pend_n=0
    while IFS=$'\t' read -r name tmo cmd; do
      [ -z "$name" ] && continue; case "$name" in \#*) continue;; esac
      [ -n "$flt" ] && [[ "$name" != *"$flt"* ]] && continue
      if [ -f $J/status/$name.done ]; then
        done_n=$((done_n+1)); printf 'DONE    %-44s %s\n' "$name" "$(cut -c1-150 $J/status/$name.done)"
      elif job_alive "$name"; then
        run_n=$((run_n+1)); printf 'RUNNING %-44s since %s\n' "$name" "$(date -r $J/status/$name.pid +%T 2>/dev/null)"
      else
        pend_n=$((pend_n+1)); printf 'PENDING %-44s\n' "$name"
      fi
    done < <(grep -v '^#' $J/queue.tsv 2>/dev/null | grep -v '^[[:space:]]*$')
    echo "== done $done_n  running $run_n  pending $pend_n"
    p=$(cat $J/supervisor.pid 2>/dev/null)
    if ! { [ -n "$p" ] && [ -r "/proc/$p/cmdline" ] && tr '\0' ' ' < "/proc/$p/cmdline" | grep -q supervisor.sh; }; then
      echo "!! supervisor NOT running (start: bash /e/oma/scratch/start_supervisor.sh)"
    fi;;
  *) echo "usage: jobs_add.sh|jobs_remove.sh|jobs_rerun.sh|jobs_status.sh";;
esac
