# Testing
## Automated (run 2026-12-24, Linux VM, Python 3.12)
`python -m unittest discover -s tests` — **19 tests, all passing**,
covering: swipe left/right, small-movement and low-confidence rejection,
pose classification, open-palm hold firing once, fist hold + cancel on
release, exit-gesture disable, cooldown + neutral re-arm, lifecycle
(no camera before slideshow, manual-only mode, manual-off sticks for the
show, manual-test sends no commands + timeout, emergency stop suspends
auto-activation, pause/dispatch/exit), camera open/read/release and
unavailable-camera error (mock capture), macOS adapter scripting
(never launches/quits PowerPoint; not-running returns False), mock adapter.
Two real bugs were found and fixed by these tests: a `0.0` timestamp
treated as missing (static poses never fired from t=0), and hand
re-entry/teleport producing a false swipe.
## Not tested (needs hardware/OS not available here)
Real webcam + MediaPipe model end-to-end; PowerPoint on Windows (COM,
Presenter View, multi-monitor, animations, multiple shows); PowerPoint on
macOS (AppleScript, Automation permission); global hotkeys on both OSes;
packaged installers; network monitoring of packaged builds; battery/CPU
on target laptops. Manual test checklist for those machines is in
PROJECT_STATUS.md / roadmap.

## UI smoke attempt (2026-12-24)
PySide6-Essentials 6.12.1 installed in a venv and pytest run: 19 passed.
Launching the Qt window headlessly (`QT_QPA_PLATFORM=offscreen`) failed in
this VM with `libEGL.so.1: cannot open shared object file` and the package
could not be installed here, so the UI has only been compile/AST-checked,
not visually run. This must be verified on a real desktop.
