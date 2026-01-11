$lines = Get-NetTCPConnection -LocalPort 8000 -ErrorAction SilentlyContinue
if ($lines) {
  foreach ($ln in $lines) {
    $thePid = $ln.OwningProcess
    Write-Host 'Killing PID' $thePid
    try {
      Stop-Process -Id $thePid -Force -ErrorAction Stop
      Write-Host 'Killed' $thePid
    } catch {
      Write-Host 'Failed to kill process:'
      Write-Host $_.Exception.Message
    }
  }
} else {
  Write-Host 'No process found on port 8000'
}
