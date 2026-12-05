# Auto-recovery after a crash / reboot: restart the resumable job supervisor (registered in HKCU ...\Run).
$p = Start-Process -FilePath 'C:\Program Files\Git\usr\bin\bash.exe' -ArgumentList @('E:\oma\scratch\start_supervisor.sh') -WorkingDirectory 'E:\oma\scratch' -WindowStyle Hidden -PassThru
"at_logon start_supervisor $($p.Id) $(Get-Date -Format 'yyyy-MM-dd HH:mm:ss')" | Out-File -Encoding ascii -Append 'E:\oma\jobs\supervisor.log'
