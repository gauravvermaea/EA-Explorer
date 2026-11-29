<#
eax-cloud: EA Explorer on AWS or Azure as native containers, from this computer (Release 14.10, D995).
It needs Terraform and the clouds own command line (aws or az), signed in. .\eax-cloud --help, and guides\cloud.md.
Python: the one eaxpy fetched into work\tools (run .\eaxpy.ps1 help once), else py or python on the PATH.
#>
$ErrorActionPreference = "Stop"
$Root = $PSScriptRoot
$Script = Join-Path $Root "cloud\eax_cloud.py"
$Tools = Join-Path $Root "work\tools"
$Uv = if ($env:EAX_UV) { $env:EAX_UV } else { Join-Path $Tools "uv.exe" }
if (-not (Test-Path $Uv)) { & (Join-Path $Root "eaxpy.ps1") help | Out-Null; $global:LASTEXITCODE = 0 }   # fetches uv and Python into work\tools
if (Test-Path $Uv) {
    $env:UV_PYTHON_INSTALL_DIR = Join-Path $Tools "python"
    $env:UV_CACHE_DIR = Join-Path $Tools "cache"
    $env:UV_PYTHON_PREFERENCE = "only-managed"
    & $Uv run --no-project --quiet --python 3.12 $Script @args
} elseif (Get-Command py -ErrorAction SilentlyContinue) { & py -3 $Script @args }
elseif (Get-Command python -ErrorAction SilentlyContinue) { & python $Script @args }
else { Write-Host "eax-cloud needs Python: run .\eaxpy.ps1 help once (it fetches its own into work\tools)." -ForegroundColor Red; exit 1 }
exit $LASTEXITCODE
