$lines = netstat -aon | Select-String ':8000'
if ($lines) {
  foreach ($m in $lines) {
    $line = $m -replace '\s{2,}',' '
    $parts = $line.Trim() -split ' '
    $pid = $parts[-1]
    Write-Host "Found listener line: $line"
    Write-Host "Killing PID $pid"
    try { Stop-Process -Id $pid -Force -ErrorAction Stop; Write-Host "Killed $pid" } catch { Write-Host "Failed to kill $pid: $($_.Exception.Message)" }
  }
} else {
  Write-Host 'No process found listening on :8000'
}
