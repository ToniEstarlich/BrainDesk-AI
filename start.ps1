$ErrorActionPreference = "Stop"
Set-Location $PSScriptRoot
if (!(Test-Path ".venv")) { py -m venv .venv }
& ".\.venv\Scripts\Activate.ps1"
python -m pip install --upgrade pip
pip install -r requirements.txt
if (!(Test-Path "data")) { New-Item -ItemType Directory "data" | Out-Null }
Write-Host "`nStarting BrainDesk AI at http://127.0.0.1:5000" -ForegroundColor Green
Start-Process "http://127.0.0.1:5000"
python app.py
