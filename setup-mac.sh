#!/usr/bin/env bash
# Gestly one-time setup (macOS). Safe to re-run.
# Creates .venv, installs dependencies, then runs the doctor check.
set -euo pipefail
cd "$(dirname "$0")"

PY=""
for candidate in python3.12 python3.11 python3; do
  if command -v "$candidate" >/dev/null 2>&1; then PY="$candidate"; break; fi
done
if [ -z "$PY" ]; then
  echo "Python 3 not found. Install Python 3.12 from python.org, then re-run setup." >&2
  exit 1
fi
echo "Using: $PY ($("$PY" --version))"

if [ ! -x ".venv/bin/python" ]; then
  echo "Creating .venv ..."
  "$PY" -m venv .venv
fi

echo "Installing dependencies (a few minutes the first time) ..."
./.venv/bin/python -m pip install --upgrade pip
if ! ./.venv/bin/python -m pip install -r requirements.txt; then
  echo "Dependency install failed - see the pip output above." >&2
  echo "Most common cause: Python 3.13+ without MediaPipe wheels. Try Python 3.12." >&2
  exit 1
fi

echo
./.venv/bin/python scripts/doctor.py || true
echo
echo "Next steps:"
echo "  1. In VS Code: Cmd+Shift+P -> Python: Select Interpreter -> .venv"
echo "  2. Terminal -> Run Task -> 'Gestly: 3 Run demo' to see the UI"
echo "  3. For the real app, put hand_landmarker.task in models/ (doctor explains),"
echo "     allow Camera + Automation (PowerPoint) permissions when prompted,"
echo "     start a PowerPoint slideshow, then run 'Gestly: 4 Run real app'"
