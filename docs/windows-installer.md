# Building the Windows installer

Gestly ships to users as **Gestly-Setup-1.0.0.exe** (Inno Setup) containing
the PyInstaller build `Gestly.exe` with the hand model, assets and config
bundled. The .exe must be compiled on Windows.

## One-click (recommended)
In VS Code: **Terminal → Run Task → “Gestly: 6 Build Windows .exe installer”**
(or `powershell -ExecutionPolicy Bypass -File build-windows.ps1`).

Prerequisites: setup done (`.venv` exists) and `models/hand_landmarker.task`
present. The script installs PyInstaller, builds `dist/Gestly/Gestly.exe`
(windowed, Gestly icon), then:
- if **Inno Setup 6** is installed → `dist/Gestly-Setup-1.0.0.exe`
  (Start-menu + optional desktop shortcut, uninstaller, per-user install);
- otherwise → `dist/Gestly-1.0.0-portable.zip` (unzip and run Gestly.exe).
  Install Inno Setup from jrsoftware.org/isdl.php and re-run for the installer.

## Verify before sharing
1. Run `dist\Gestly\Gestly.exe` — dashboard opens with Gestly icon.
2. Start a PowerPoint slideshow — notch shows “Gestly is active”, gestures work.
3. Install via Gestly-Setup on a clean Windows user/machine if possible.

## Honest limits
- The installer is **unsigned**: Windows SmartScreen will warn
  (“Windows protected your PC” → More info → Run anyway) until a code-signing
  certificate is used.
- Not yet clean-machine tested as of 1.0.0.
