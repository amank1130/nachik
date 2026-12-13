param(
    [ValidateSet('test', 'experiment')]
    [string]$Mode = 'test',
    [string]$Out = 'runs/local-01',
    [string]$PythonPath
)

$ErrorActionPreference = 'Stop'
if (-not $PythonPath) {
    $PythonPath = Join-Path $env:APPDATA 'uv\python\cpython-3.13.14-windows-x86_64-none\python.exe'
    if (-not (Test-Path -LiteralPath $PythonPath)) {
        $taskPythonCommand = Get-Command python -ErrorAction SilentlyContinue
        if ($taskPythonCommand) { $PythonPath = $taskPythonCommand.Source }
    }
}
if (-not (Test-Path -LiteralPath $PythonPath)) {
    throw 'Pass -PythonPath with the path to a working Python 3.11+ interpreter.'
}
Push-Location $PSScriptRoot
try {
    if ($Mode -eq 'test') {
        & $PythonPath -m unittest discover -s tests -v
    } else {
        & $PythonPath -m nachik --config configs/prototype-v01.json --out $Out
    }
    $taskExitCode = $LASTEXITCODE
} finally {
    Pop-Location
}
exit $taskExitCode
