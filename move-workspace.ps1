# PowerShell launcher — cwd = script directory; forwards args to Python CLI.
Set-Location -LiteralPath $PSScriptRoot

$python = Join-Path $PSScriptRoot ".venv\Scripts\python.exe"
if (-not (Test-Path -LiteralPath $python)) {
    $python = "python"
}

& $python -m move_workspace @args
exit $LASTEXITCODE
