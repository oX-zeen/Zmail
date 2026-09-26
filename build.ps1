$ErrorActionPreference = 'Stop'
$ProjectRoot = Split-Path -Parent $MyInvocation.MyCommand.Path
Set-Location -LiteralPath $ProjectRoot

python -m unittest discover -s tests -v
python -m PyInstaller --noconfirm --clean Zmail.spec

Write-Host ""
Write-Host "Build complete: $ProjectRoot\dist\Zmail.exe" -ForegroundColor Green
Write-Host "This is a standalone executable; no _internal folder is required." -ForegroundColor Green
