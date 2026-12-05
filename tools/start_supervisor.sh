#!/bin/bash
# (Re)start the resumable job supervisor outside ZCode's process tree; a no-op if it is already running.
export PATH="/usr/bin:/bin:/mingw/bin:/e/oma/bin:/c/Users/Administrator/.elan/bin:/c/Program Files/GitHub CLI:$PATH"
J=/e/oma/jobs; mkdir -p $J/status $J/logs
p=$(cat $J/supervisor.pid 2>/dev/null)
if [ -n "$p" ] && [ -r "/proc/$p/cmdline" ] && tr '\0' ' ' < "/proc/$p/cmdline" 2>/dev/null | grep -q supervisor.sh; then
  echo "supervisor already running (pid $p)"; exit 0
fi
rm -f $J/STOP
bash /e/oma/scratch/detached.sh 'bash /e/oma/scratch/supervisor.sh'
