$python = "C:\Users\user\medical-diagnosis-agent\backend\.venv\Scripts\python.exe"
$wd = "C:\Users\user\medical-diagnosis-agent\backend"
Write-Host "Starting uvicorn with app-dir $wd"
Start-Process -FilePath $python -ArgumentList '-m', 'uvicorn', 'app:app', '--app-dir', $wd, '--port', '8000', '--reload' -WorkingDirectory $wd -WindowStyle Hidden
Write-Host 'uvicorn (app-dir) start requested.'
