#!/bin/bash
# Run a bash command string fully detached from ZCode's process tree (survives ZCode being updated / killed).
# usage: detached.sh "<bash command string>" [windows workdir]
# The command is written to a wrapper script in /e/oma/scratch/detached_jobs/ and started through WMI
# (Win32_Process.Create), so its parent is the WMI provider host, not this shell.  The wrapper sets PATH itself
# because the WMI environment does not contain Git's /usr/bin.
cmd="$1"; wd="${2:-E:\\oma\\scratch}"
wdp=$(cygpath -u "$wd")
d=/e/oma/scratch/detached_jobs; mkdir -p "$d"
f="$d/job_$(date +%H%M%S)_$$.sh"
{
  echo 'export PATH="/usr/bin:/bin:/mingw/bin:/e/oma/bin:/c/Users/Administrator/.elan/bin:/c/Program Files/GitHub CLI:$PATH"'
  echo "cd '$wdp'"
  echo "$cmd"
} > "$f"
wf=$(cygpath -w "$f")
powershell -NoProfile -ExecutionPolicy Bypass -File "E:\\oma\\scratch\\detached.ps1" -Script "$wf" -WorkDir "$wd" | grep -v "^$"
echo "wrapper: $f"
