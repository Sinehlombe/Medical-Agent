try {
  $r = Invoke-RestMethod -Method Post -Uri 'http://localhost:8000/reset' -TimeoutSec 5
  $r | ConvertTo-Json -Depth 5
} catch {
  Write-Host 'ERROR:' $_.Exception.Message
  exit 1
}
