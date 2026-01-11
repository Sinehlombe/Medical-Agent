$python = "C:\Users\user\medical-diagnosis-agent\backend\.venv\Scripts\python.exe"
$wd = "C:\Users\user\medical-diagnosis-agent"
Write-Host "Starting uvicorn with $python"
Start-Process -FilePath $python -ArgumentList '-m', 'uvicorn', 'backend.app:app', '--port', '8000', '--reload' -WorkingDirectory $wd -WindowStyle Hidden
Write-Host 'uvicorn start requested.'
