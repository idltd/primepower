$ErrorActionPreference = "Stop"
$env:PYTHONPATH = Join-Path $PSScriptRoot "src"
Set-Location $PSScriptRoot
Write-Host "Loading the visual explorer. Startup usually takes 30-45 seconds..."
py scripts/explorer_server.py
