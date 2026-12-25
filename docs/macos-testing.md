# macOS testing — required before claiming Mac support / production v1.0

Status: **not yet tested on a real Mac.** Windows is verified; macOS code
(AppleScript adapter, camera, notch) is implemented but unverified.

## Who can test
Any Mac (Apple Silicon first; Intel separately) with Microsoft PowerPoint
and a webcam. A friend's Mac is fine — send them `Gestly-1.0.0.zip` plus
`models/hand_landmarker.task`, or the `.dmg` built by `build-mac.sh`.

## Steps on the Mac
```bash
bash setup-mac.sh                 # venv + dependencies
cp /path/to/hand_landmarker.task models/
./.venv/bin/python scripts/doctor.py
./.venv/bin/python -m gestly.app.main
```
Grant when asked: **Camera** permission, and **Automation** permission
(System Settings → Privacy & Security → Automation → Gestly/Python →
Microsoft PowerPoint). Global hotkey may need Accessibility/Input Monitoring.

## Checklist (record pass/fail for each)
- [ ] App launches, dark Gestly icon in Dock/menu bar
- [ ] Doctor check passes; camera preview + hand landmarks in Calibration
- [ ] Slideshow start → transparent notch at top-centre: "Gestly is active"
- [ ] ✌️ next slide, ☝️ previous (both hands)
- [ ] ✋ pause/resume, ✊ hold exits slideshow (PowerPoint stays open)
- [ ] Notch transparent over slide, dims after 4s, wakes on gesture
- [ ] Camera released when slideshow ends (camera light off)
- [ ] Manual test mode sends no commands; emergency stop works
- [ ] Hotkey Control+Option+G toggles
- [ ] `bash build-mac.sh` produces Gestly.app + .dmg; .dmg installs/launches

## Honest limits until tested
- Unsigned/unnotarized: Gatekeeper needs right-click → Open.
- Intel Mac MediaPipe wheel availability must be confirmed on Intel hardware.
- Do not claim macOS support in release notes until this checklist passes.
