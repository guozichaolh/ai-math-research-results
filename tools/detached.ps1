# Launch a bash script fully detached from the calling process tree (survives the caller / ZCode being killed).
# WMI (Win32_Process.Create) makes the process a child of the WMI provider host, not of the caller's job.
param([Parameter(Mandatory = $true)][string]$Script, [string]$WorkDir = 'E:\oma\scratch')
$bash = 'C:\Program Files\Git\usr\bin\bash.exe'
if (-not (Test-Path $bash)) { "bash not found at $bash"; exit 1 }
$inner = Join-Path $WorkDir 'detached_jobs\oma_detached_inner.ps1'
$log = Join-Path $WorkDir 'detached_jobs\inner.log'
@'
param([string]$Bash, [string]$Script, [string]$WorkDir)
$log = Join-Path $WorkDir 'detached_jobs\inner.log'
try {
  $p = Start-Process -FilePath $Bash -ArgumentList @($Script) -WorkingDirectory $WorkDir -WindowStyle Hidden -PassThru
  "started $($p.Id) for $Script at $(Get-Date -Format HH:mm:ss)" | Out-File -Encoding ascii -Append $log
  $p.Id | Out-File -Encoding ascii (Join-Path $WorkDir 'detached_jobs\last_pid.txt')
} catch {
  "ERROR $_ at $(Get-Date -Format HH:mm:ss)" | Out-File -Encoding ascii -Append $log
}
'@ | Set-Content -Path $inner -Encoding ASCII
$r = Invoke-CimMethod -ClassName Win32_Process -MethodName Create -Arguments @{
    CommandLine = 'powershell.exe -NoProfile -ExecutionPolicy Bypass -WindowStyle Hidden -File "' + $inner + '" -Bash "' + $bash + '" -Script "' + $Script + '" -WorkDir "' + $WorkDir + '"'
    CurrentDirectory = $WorkDir
}
"created pid=$($r.ProcessId) rc=$($r.ReturnValue)"
