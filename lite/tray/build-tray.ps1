# Builds EA Explorer Lite's tray app into one executable: lite\dist\EA Explorer Lite.exe (R27.9, D1078).
# The owner runs it (D1073: written here, never run for him). Needs Python 3.12 on this computer.
#   .\lite\tray\build-tray.ps1
$ErrorActionPreference = "Stop"
$here = Split-Path -Parent $MyInvocation.MyCommand.Path
$lite = Split-Path -Parent $here
$venv = Join-Path $lite ".venv-tray"
if (-not (Test-Path $venv)) { python -m venv $venv }
& (Join-Path $venv "Scripts\python.exe") -m pip install --quiet --disable-pip-version-check -r (Join-Path $here "requirements.txt")
if ($LASTEXITCODE -ne 0) { throw "The tray app's packages were not installed (above): nothing was built." }
& (Join-Path $venv "Scripts\pyinstaller.exe") --noconfirm --onefile --windowed --name "EA Explorer Lite" `
    --distpath (Join-Path $lite "dist") --workpath (Join-Path $lite "build") --specpath (Join-Path $lite "build") `
    (Join-Path $here "eax_tray.py")
if ($LASTEXITCODE -ne 0) { throw "The tray app was not built (above)." }
Write-Host "Built: $(Join-Path $lite 'dist\EA Explorer Lite.exe')" -ForegroundColor Green
