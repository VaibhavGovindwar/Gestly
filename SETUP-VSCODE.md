# Gestly in VS Code — the short way

You already unzipped Gestly and opened the folder. This add-on turns
the manual setup into numbered VS Code tasks.

## Add these files

Unzip `Gestly-vscode-setup.zip` **into your existing Gestly
folder** and let it merge/overwrite. You should end up with `.vscode/`,
`setup-windows.ps1`, `setup-mac.sh`, and `scripts/doctor.py` alongside
`README.md` and `requirements.txt`. If you instead see a second
`Gestly` folder inside the first, move its contents up one level —
VS Code must be opened at the project root (where `requirements.txt` is).

## Run, in order

In VS Code: **Terminal → Run Task…**, then:

1. **Gestly: 1 Setup (venv + dependencies)** — creates `.venv` and
   installs PySide6, OpenCV, MediaPipe, pynput (and pywin32 on Windows).
   A few minutes the first time. Safe to re-run.
2. **Ctrl+Shift+P** (Mac: Cmd+Shift+P) → **Python: Select Interpreter** →
   choose the one inside `.venv`.
3. **Gestly: 3 Run demo** — mock PowerPoint, no camera or model
   needed. This proves the UI runs on your machine.
4. **Gestly: 5 Run tests** — expect 19 tests, all passing.
5. For the real app: download `hand_landmarker.task` from Google's
   [MediaPipe Hand Landmarker page](https://ai.google.dev/edge/mediapipe/solutions/vision/hand_landmarker)
   into `models/`, run **Gestly: 2 Doctor check** until it says
   "Real-app ready", start a PowerPoint slideshow, then
   **Gestly: 4 Run real app**.

Swipe right = next slide, swipe left = previous, open palm = pause,
hold a fist ~1.5s = exit slideshow. Manual toggle: **Ctrl+Alt+Shift+G**
on Windows, **Control+Option+G** on Mac.

## If something fails

Run **Gestly: 2 Doctor check** first — it names the exact missing
piece (Python version, a dependency, the model file, PowerPoint) and
what to do about it. Paste its output (or any terminal error) to Luna
and she'll walk you through the fix.

Common ones:

- **Setup fails installing MediaPipe** → you're probably on Python
  3.13+. Install Python 3.12, delete `.venv`, re-run setup.
- **"Hand model not found"** → the file must be exactly
  `models/hand_landmarker.task`, not `hand_landmarker.task.txt`.
- **Camera won't open** → close Zoom/Teams/other camera apps; check OS
  camera privacy settings; try `camera_index: 1` in
  `config/settings.json`.
- **Slides don't move** → the slideshow must actually be running (not
  just PowerPoint open). On Mac, allow System Settings → Privacy &
  Security → Automation → PowerPoint.
