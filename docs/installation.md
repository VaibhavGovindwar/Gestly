# Installation
## From source (developers)
```
python -m venv .venv && .venv/bin/pip install -r requirements.txt
# place hand_landmarker.task in models/ (see models/README.md)
python -m gestly.app.main          # real camera + PowerPoint
python -m gestly.app.main --demo   # mock adapter/tracker, no camera needed
```
Windows additionally needs pywin32 (in requirements, Windows-only marker).
macOS: grant Camera permission, and Automation permission for PowerPoint
when prompted (System Settings > Privacy & Security > Automation).
## Installers
Windows Inno Setup script and macOS dmg/notarization steps are in
`installers/`. They have **not** been built or tested on clean Windows /
Mac machines yet — see PROJECT_STATUS.md. Do not treat them as releases.
## Troubleshooting
- "Hand model not found": put `hand_landmarker.task` in `models/`.
- Camera won't open: another app may hold it, or OS camera permission is off.
- Hotkey does nothing: install `pynput`; on macOS grant Accessibility /
  Input Monitoring; check for conflicts and change the combo in settings.
- Slides don't move on Mac: Automation permission for PowerPoint is denied.
