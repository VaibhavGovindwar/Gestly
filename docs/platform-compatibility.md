# Platform compatibility
| Platform | Status | Notes |
|---|---|---|
| Windows 10/11 | Implemented, **unverified** (no Windows machine in this environment) | COM via pywin32 `GetActiveObject` (never launches PowerPoint); `SlideShowWindows(1).View.Next/Previous/Exit`; Presenter View / multi-monitor / multiple shows need on-device tests. Default hotkey Ctrl+Alt+Shift+G because Win+Shift+G belongs to Game Bar. |
| macOS Apple Silicon | Implemented, **unverified** (no Mac here) | AppleScript via osascript; `is running` check avoids launching PowerPoint; 1 s polling; Automation permission required (System Settings > Privacy & Security > Automation); no Screen Recording permission requested. |
| macOS Intel | Unknown | Depends on MediaPipe + PySide6 wheel availability at build time; verify before promising. |
| Linux | Dev/demo only | Mock adapter; used for the automated tests in this repo. Not a release target. |
