#!/bin/bash
# Gestly macOS build: dist/Gestly.app + dist/Gestly-1.1.0.dmg (unsigned).
set -e
cd "$(dirname "$0")"
PY="./.venv/bin/python"
[ -x "$PY" ] || { echo "Run setup first: bash setup-mac.sh"; exit 1; }
[ -f models/hand_landmarker.task ] || { echo "models/hand_landmarker.task missing"; exit 1; }
"$PY" -m pip install --upgrade pyinstaller
"$PY" -m PyInstaller gestly-mac.spec --noconfirm
[ -d dist/Gestly.app ] || { echo "Build failed"; exit 1; }
hdiutil create -volname Gestly -srcfolder dist/Gestly.app -ov -format UDZO dist/Gestly-1.1.0.dmg
echo "Built dist/Gestly.app and dist/Gestly-1.1.0.dmg (unsigned: right-click > Open first launch)"
