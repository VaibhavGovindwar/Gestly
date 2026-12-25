# Gestly Windows build: creates dist\Gestly\Gestly.exe and, if Inno Setup
# is installed, dist\Gestly-Setup-1.0.0.exe. Run from the Gestly folder:
#   powershell -ExecutionPolicy Bypass -File build-windows.ps1
$ErrorActionPreference = "Stop"
Set-Location $PSScriptRoot
$py = ".\.venv\Scripts\python.exe"
if (-not (Test-Path $py)) { Write-Host "Run setup first (VS Code task 'Gestly: 1 Setup')." -ForegroundColor Red; exit 1 }
if (-not (Test-Path "models\hand_landmarker.task")) {
    Write-Host "models\hand_landmarker.task missing - copy it in first, or the installer will have no hand model." -ForegroundColor Red; exit 1 }
Write-Host "Installing PyInstaller..."
& $py -m pip install "pyinstaller==6.11.1"  # pinned: newer PyInstaller crashes on Python 3.10
Write-Host "Building Gestly.exe (a few minutes)..."
& $py -m PyInstaller gestly.spec --noconfirm
if (-not (Test-Path "dist\Gestly\Gestly.exe")) { Write-Host "Build failed - see output above." -ForegroundColor Red; exit 1 }
Write-Host "Built dist\Gestly\Gestly.exe" -ForegroundColor Green
$iscc = @("$env:ProgramFiles\Inno Setup 7\ISCC.exe","$env:ProgramFiles(x86)\Inno Setup 7\ISCC.exe","$env:ProgramFiles(x86)\Inno Setup 6\ISCC.exe","$env:ProgramFiles\Inno Setup 6\ISCC.exe",
          "$env:LOCALAPPDATA\Programs\Inno Setup 6\ISCC.exe") | Where-Object { Test-Path $_ } | Select-Object -First 1
if ($iscc) {
    Write-Host "Building installer with Inno Setup..."
    & $iscc "installers\windows\gestly.iss"
    Write-Host "Installer: dist\Gestly-Setup-1.0.0.exe" -ForegroundColor Green
} else {
    Write-Host "Inno Setup not found - portable build ready instead." -ForegroundColor Yellow
    Write-Host "Install Inno Setup 6 (jrsoftware.org/isdl.php), re-run this script for Gestly-Setup-1.0.0.exe,"
    Write-Host "or zip the dist\Gestly folder and share it - users run Gestly.exe directly."
    Compress-Archive -Path "dist\Gestly" -DestinationPath "dist\Gestly-1.0.0-portable.zip" -Force
    Write-Host "Portable zip: dist\Gestly-1.0.0-portable.zip" -ForegroundColor Green
}
