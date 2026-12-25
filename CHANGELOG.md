# Changelog
## 1.0.0 — 2026-12-25
Production release package: version 1.0.0 across app/installers, official dark Gestly icon embedded in exe/installer/shortcuts/macOS app, transparent auto-dimming notch, release notes. Windows verified; macOS to be tested by Vaibhav on both systems.

## 4.0.2 — 2026-12-25
Notch is now transparent black liquid glass (slide shows through), click-through so it never blocks PowerPoint, and auto-dims after 4s during a presentation, waking on any gesture/state change.

## 4.0.1 — 2026-12-25
Notch redesigned per reference: solid black rounded pill at top-centre under the camera, status text left, coloured dot right. Official Gestly logo (blue hand-swipe mark) adopted for icon/wordmark. Test build before production v1.0.

## 4.0.0 — 2026-12-25
Rebranded from GestureDeck to **Gestly** (wordmark logo: the g is the two-finger hand). Floating notch overlay showing "Gestly is active".
First on-device verified release (Windows, ASUS laptop):
- Finger-count navigation with either hand: two fingers = next slide,
  one finger = previous slide (replaces swipe motion, which proved
  unreliable on a real webcam). Open palm = pause/resume, held fist =
  exit slideshow with countdown.
- Windows camera fix: DirectShow backend tried before Media Foundation
  (MSMF opened the camera but could not grab frames); frame-verified
  backend selection plus scripts/camera_test.py diagnostic.
- Both hands tracked; the hand showing a recognisable pose is used.
- Mirrored calibration preview with live hand position.
- Verified on Windows: camera, hand/finger detection, PowerPoint
  slideshow exit and slide navigation via COM.
- 20 automated tests passing. macOS remains unverified on-device.
## 0.1.0 — 2026-12-24
First prototype: gesture engine, lifecycle, PySide6 UI, Windows/macOS PowerPoint adapters (unverified on-device), 19 automated tests.
