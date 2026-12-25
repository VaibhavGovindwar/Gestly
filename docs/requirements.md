# Requirements
## Functional
- FR1 Detect a running PowerPoint slideshow (not merely PowerPoint open)
  and, in automatic/both mode, start camera + tracking; release camera
  when the show ends. Implemented in `core/lifecycle.py` + adapters;
  OS-level detection unverified on Windows/macOS.
- FR2 Manual toggle via global hotkey (Win: Ctrl+Alt+Shift+G — Win+Shift+G
  conflicts with Windows Game Bar; macOS: Control+Option+G) and UI button.
- FR3 Activation modes automatic/manual/both (default both); manual-off
  during a show sticks until the show ends.
- FR4 Gestures: swipe right/left, open-palm pause, fist-hold exit with
  visible countdown and cancel-on-release. Exit never quits PowerPoint.
- FR5 Manual activation without a slideshow = preview/test only, no
  commands, 5-minute idle timeout.
- FR6 Emergency stop releases camera and suspends auto-activation.
- FR7 Dashboard, Calibration, Gesture settings, General settings, tray /
  menu-bar controls. UI must not steal focus from PowerPoint.
## Non-functional
- Local processing only; no account, no recording, no upload, no telemetry
  in app code. Clear camera-on indication; immediate camera release.
- Reject low-confidence detections; smoothing; cooldown; neutral re-arm.
- Shared core separate from Windows/macOS adapters; tracker replaceable.
