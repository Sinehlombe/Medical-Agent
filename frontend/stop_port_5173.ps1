$lines = Get-NetTCPConnection -LocalPort 5173 -ErrorAction SilentlyContinue
if ($lines) {
  foreach ($ln in $lines) {
    $thePid = $ln.OwningProcess
    Write-Host ('Killing PID {0} (port 5173)' -f $thePid)
    try { Stop-Process -Id $thePid -Force -ErrorAction Stop; Write-Host ('Killed {0}' -f $thePid) } catch { Write-Host ('Failed to kill {0}: {1}' -f $thePid, $_.Exception.Message) }
  }
} else {
  Write-Host 'No process found listening on :5173'
}
