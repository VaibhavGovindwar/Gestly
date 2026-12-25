# Gestly one-time setup (Windows). Safe to re-run.
# Creates .venv, installs dependencies, then runs the doctor check.
$ErrorActionPreference = "Stop"
Set-Location $PSScriptRoot

$py = $null
foreach ($candidate in @(@("py", "-3.12"), @("py", "-3.11"), @("python"))) {
    try {
        $exe = $candidate[0]
        $pre = @($candidate | Select-Object -Skip 1)
        & $exe @pre --version *> $null
        if ($LASTEXITCODE -eq 0) { $py = $candidate; break }
    } catch { }
}
if (-not $py) {
    Write-Host "Python not found. Install Python 3.12 from python.org" -ForegroundColor Red
    Write-Host "and tick 'Add Python to PATH' during installation, then re-run setup."
    exit 1
}
Write-Host "Using: $($py -join ' ')"

if (-not (Test-Path ".venv\Scripts\python.exe")) {
    Write-Host "Creating .venv ..."
    $exe = $py[0]
    $pre = @($py | Select-Object -Skip 1)
    & $exe @pre -m venv .venv
}

$venvPy = ".\.venv\Scripts\python.exe"
Write-Host "Installing dependencies (a few minutes the first time) ..."
& $venvPy -m pip install --upgrade pip
& $venvPy -m pip install -r requirements.txt
if ($LASTEXITCODE -ne 0) {
    Write-Host "Dependency install failed - see the pip output above." -ForegroundColor Red
    Write-Host "Most common cause: Python 3.13+ without MediaPipe wheels. Try Python 3.12."
    exit 1
}

Write-Host ""
& $venvPy scripts\doctor.py
Write-Host ""
Write-Host "Next steps:"
Write-Host "  1. In VS Code: Ctrl+Shift+P -> Python: Select Interpreter -> .venv"
Write-Host "  2. Terminal -> Run Task -> 'Gestly: 3 Run demo' to see the UI"
Write-Host "  3. For the real app, put hand_landmarker.task in models\ (doctor explains),"
Write-Host "     start a PowerPoint slideshow, then run 'Gestly: 4 Run real app'"
