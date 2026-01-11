# PowerShell helper to start backend and frontend in separate windows for development
# Usage: Right-click -> Run with PowerShell or run from an elevated PowerShell session.

$root = "c:\Users\user\medical-diagnosis-agent"

# Start backend
$backendCmd = "cd '$root\\backend'; .\\.venv\\Scripts\\python.exe -m uvicorn app:app --reload --host 127.0.0.1 --port 8000"
Start-Process -FilePath 'powershell.exe' -ArgumentList '-NoExit', "-Command", $backendCmd

# Start frontend (Vite)
$frontendCmd = "cd '$root\\frontend'; npm run dev -- --host"
Start-Process -FilePath 'powershell.exe' -ArgumentList '-NoExit', "-Command", $frontendCmd

Write-Host "Started backend and frontend in separate PowerShell windows." -ForegroundColor Green
