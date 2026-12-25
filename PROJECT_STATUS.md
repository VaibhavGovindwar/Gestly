# Project status — Gestly 1.0.0 (2026-12-25) — 2026-12-24
Environment used: Linux x86-64 VM, Python 3.12, no webcam, no Windows,
no macOS, no PowerPoint. Statuses reflect that honestly.

| Component | Status | Evidence |
|---|---|---|
| Desktop UI | Tested | Running on user's Windows laptop; dashboard/calibration used during verification |
| Camera | Tested | Real ASUS webcam works after DirectShow fallback (MSMF could not grab frames); mock tests also pass |
| Hand tracking | Tested | Real hand + fist detected on user's Windows laptop 2026-12-25 |
| Gesture recognition | Tested | Finger-count poses verified on real hand 2026-12-25; 20 automated tests |
| Windows PowerPoint | Tested | Verified on user's ASUS Windows laptop 2026-12-25: finger navigation + fist exit via COM |
| macOS PowerPoint | In progress | AppleScript adapter implemented; scripting logic unit-tested with a fake runner; **unverified — no Mac** |
| Privacy testing | In progress | No networking imports in app code (scripts/check_no_network.py passes); packaged-build traffic monitoring not done |
| Automated tests | Tested | 19 tests passing (`python -m unittest discover -s tests`, Linux/Python 3.12) |
| Windows packaging | Not started | Inno Setup + PyInstaller/CI prepared; not built on Windows |
| macOS packaging | Not started | dmg/signing/notarization steps documented; not built on a Mac |

## Next verification steps (in order)
1. Windows laptop + PowerPoint + webcam: slideshow detect, next/prev/exit,
   Presenter View, multi-monitor, hotkey, camera release, installer.
2. Apple-Silicon Mac + PowerPoint + webcam: same, plus Automation
   permission flow; check Intel wheel availability separately.
3. Real-hand tuning: sensitivity, accidental gestures, multiple hands,
   lighting/distance; record CPU/RAM/FPS with scripts/benchmark.py.
4. Network-monitor packaged builds on both OSes before any
   "zero network" claim.

- macOS: implemented, NOT tested on a real Mac (see docs/macos-testing.md). Decision 2026-12-25: test on a Mac (own/friend's) and WAIT for Mac pass before production v1.0.
