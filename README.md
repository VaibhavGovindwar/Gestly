<p align="center"><img src="assets/gestly-wordmark.png" width="520" alt="Gestly"></p>

<p align="center"><b>Present with two fingers.</b> ✌️ next slide · ☝️ previous · ✋ pause · ✊ exit</p>
<p align="center">Touchless PowerPoint controller for Windows & macOS · local-only camera processing · no account</p>

Control Microsoft PowerPoint slides with hand gestures through your laptop
webcam. No clicker, no walking back to the laptop, no cloud processing.

> **Status: Windows v1.2.1 + Mac v1.0.1.** Verified on Windows hardware (camera, gestures,
> PowerPoint COM, transparent notch). Mac build is Apple Silicon, unsigned (right-click → Open first launch) — see [PROJECT_STATUS.md](PROJECT_STATUS.md)
> for exactly what is and isn't proven.

## Problem
Presenters must return to their laptop or carry a physical remote to move
between slides. Gestly lets them navigate from a distance with
natural hand movements, activating automatically when a slideshow starts
and releasing the camera when it ends.

## Features
- Automatic activation when a PowerPoint slideshow starts (camera stays
  off while PowerPoint is merely open); manual toggle via global hotkey
  (Windows Ctrl+Alt+Shift+G, macOS Control+Option+G) or the UI.
- Activation modes: automatic / manual / both (default both). Manual-off
  during a show sticks until the show ends; emergency stop releases the
  camera and suspends auto-activation.
- Transparent black-glass **notch** at top-centre under the camera —
  "Gestly is active", click-through, auto-dims over your slide.
- Small, reliable gesture set with confidence rejection, smoothing,
  cooldown and neutral re-arming to avoid accidental triggers.
- Local-only processing: no account, no recording, no upload, no telemetry
  in app code. See [docs/privacy.md](docs/privacy.md) for what is and
  isn't yet verified in packaged builds.

## Gestures
| Gesture | Action |
|---|---|
| Two fingers ✌️ | Next slide |
| One finger ☝️ | Previous slide |
| Open palm (hold ~0.4 s) | Pause / resume gesture control |
| Closed fist (hold ~1.5 s, countdown, release to cancel) | Exit slideshow (never quits PowerPoint) |

## Supported platforms & software
Windows 10/11 and macOS (Apple Silicon first; Intel depends on dependency
wheels) with Microsoft PowerPoint desktop. Google Slides / LibreOffice /
PDF are future work, deliberately not in the MVP.

## How it works
Webcam frames → MediaPipe Hand Landmarker (21 landmarks, Apache-2.0,
chosen after evaluating MMPose/RTMPose, OpenPose, YOLO pose and ONNX
models — see [docs/hand-tracking-research.md](docs/hand-tracking-research.md))
→ gesture engine (swipe/pose, cooldown, re-arm) → lifecycle validator →
PowerPoint adapter (COM on Windows, AppleScript on macOS). Architecture
and Mermaid diagrams: [docs/architecture.md](docs/architecture.md).

## Download & installation (beginner friendly)

### Step 0 — What you need
- A Windows 10/11 PC **or** a Mac
- Microsoft PowerPoint (desktop app) installed
- A webcam (built-in laptop camera is fine)
- That's it for the installer. Python is only needed for the source option.

### Step 1 — Download the right file
Download **only one** file for your computer (direct link below, or via this repo's [**Releases** page](https://github.com/VaibhavGovindwar/Gestly/releases/latest)):

| Your computer | Download this file |
|---|---|
| Windows | [`Gestly-Setup-1.2.1.exe`](https://github.com/VaibhavGovindwar/Gestly/releases/download/v1.2.1-mac-v1.0.1/Gestly-Setup-1.2.1.exe) |
| Mac (Apple Silicon) | [`Gestly-1.0.1.dmg`](https://github.com/VaibhavGovindwar/Gestly/releases/download/v1.2.1-mac-v1.0.1/Gestly-1.0.1.dmg) |

> Don't download the green **Code** button ZIP unless you want the source
> code (Option C below). Beginners should use the `.exe` / `.dmg` above.

### Option A — Windows installation
1. Open your **Downloads** folder and double-click
   [**`Gestly-Setup-1.2.1.exe`**](https://github.com/VaibhavGovindwar/Gestly/releases/download/v1.2.1-mac-v1.0.1/Gestly-Setup-1.2.1.exe) (you'll see the Gestly icon on it).
2. If Windows shows **"Windows protected your PC"**, click
   **More info → Run anyway**. (This appears because the app is not yet
   code-signed; it does not mean the file is harmful.)
3. Click **Next → Install**. Tick **"Create a desktop shortcut"** if you
   want the Gestly icon on your desktop.
4. Click **Finish**. Gestly opens automatically.
5. Allow camera access if Windows asks
   (Settings → Privacy & security → Camera → let desktop apps use it).

### Option B — Mac installation
1. Open your **Downloads** folder and double-click
   [**`Gestly-1.0.1.dmg`**](https://github.com/VaibhavGovindwar/Gestly/releases/download/v1.2.1-mac-v1.0.1/Gestly-1.0.1.dmg).
2. A window opens — **drag the Gestly icon into the Applications folder**.
3. Open **Applications**, **right-click Gestly → Open**, then click
   **Open** again. (Only needed the first time, because the app is not
   yet notarized by Apple.)
4. Allow **Camera** permission when macOS asks.
5. Start a PowerPoint slideshow once and allow **Automation** permission
   for PowerPoint when asked (System Settings → Privacy & Security →
   Automation → Gestly → Microsoft PowerPoint).

### Step 2 — Your first presentation (both Windows & Mac)
1. Open **Gestly**. The dashboard should say it is watching.
2. Open your presentation in **PowerPoint** and start the **slideshow**
   (F5 on Windows, or Slide Show → From Beginning).
3. A transparent notch appears at the top-centre of the screen:
   **"Gestly is active ●"**. Your camera turns on only now.
4. Show your hand to the camera, about an arm's length away:
   ✌️ two fingers = next slide · ☝️ one finger = previous ·
   ✋ open palm = pause · ✊ fist hold = exit slideshow.
5. End the slideshow normally — Gestly releases your camera automatically
   (camera light turns off).

### Option C — Run from source (developers)
1. Click the green **Code** button on GitHub → **Download ZIP**, then unzip
   it. You get a folder named `Gestly` — open that folder (if there is a
   second `Gestly` folder inside, open the inner one).
2. Install Python 3.11 or 3.12 from [python.org](https://www.python.org/downloads/)
   (on Windows, tick **"Add Python to PATH"**).
3. Download `hand_landmarker.task` (see [models/README.md](models/README.md)) and put it in
   the `models/` folder inside `Gestly`.
4. Open the folder in [VS Code](https://code.visualstudio.com/) → **Terminal → Run Task →
   "Gestly: 1 Setup"** (creates the environment and downloads packages).
5. Then **Terminal → Run Task → "Gestly: 4 Run real app"**.
   Or manually:
   ```
   python -m venv .venv
   .venv/bin/pip install -r requirements.txt   # Windows: .venv\Scripts\pip
   python -m gestly.app.main --demo            # try UI, no camera
   python -m gestly.app.main                   # real camera + PowerPoint
   python -m pytest -q                         # 20 automated tests
   ```
6. To build your own installer: Windows task
   "Gestly: 6 Build Windows .exe installer", or on Mac `bash build-mac.sh`.

### Troubleshooting
- **Camera not detected:** close Zoom/Teams/other camera apps, check the
  camera permission above, then restart Gestly. Run
  `python scripts/camera_test.py` to see which camera index works.
- **Gestures not changing slides:** make sure the **slideshow** is running
  (not just PowerPoint open), your hand is well lit and fully in frame,
  and Gestly is not paused (✋ toggles pause).
- **Notch not visible:** it only appears during a slideshow or manual
  start, and dims after 4 seconds — show a gesture to wake it.
- **Mac: PowerPoint doesn't respond:** check the Automation permission in
  Option B step 5, then restart Gestly and the slideshow.

## System requirements
Python 3.10+ for source use; a webcam; PowerPoint desktop on Windows or
macOS for real slide control. CPU-only inference by design.

## Technology stack
Python, PySide6 (desktop UI), OpenCV (camera), MediaPipe Hand Landmarker
(hand tracking), pywin32 COM (Windows), AppleScript (macOS), pynput
(global hotkey).

## Existing solutions and how Gestly differs
Gesture slide control already exists; Gestly is not the first.
Examples found during research:
- [SlideWand](https://github.com/AXIOVEX/slidewand) — native macOS app
  (Swift + Apple Vision), wave/palm/fist gestures sent as arrow keys to
  any focused app. macOS-only; keyboard-simulation based.
- [Gesture Digita](https://github.com/Xer0bit/Guesture-Digita) — Python
  project with finger-pose gestures plus pointer/drawing modes for
  PowerPoint/PDF.
- [Enhanced PowerPoint Controller](https://github.com/Subikson123/Enhanced-PowerPoint-Controller-using-Gestures-and-Voice)
  — Windows Python/MediaPipe gestures + voice, COM with keystroke fallback.
- [ppt-remote](https://github.com/Pranav-Conova/ppt-remote) — browser-based
  gesture remote / phone clicker; decks are opened in the browser.

Gestly's intended position: a cross-platform (Windows + macOS)
native desktop app that integrates with PowerPoint itself (COM /
AppleScript, not just keystrokes), activates only during a slideshow and
releases the camera afterwards, uses a deliberately small gesture set
with anti-accident safeguards (cooldown, re-arm, fist-exit countdown),
and processes video locally with no account. Windows reliability is verified on real hardware; macOS verification
is in progress ([docs/macos-testing.md](docs/macos-testing.md)).

## Repository structure
[gestly/core](gestly/core) (camera, tracker interface, gestures, lifecycle,
config), [gestly/integrations](gestly/integrations) (PowerPoint adapters),
[gestly/desktop](gestly/desktop) (PySide6 UI), [tests/](tests/), [docs/](docs/), [installers/](installers/), [scripts/](scripts/) (benchmark, no-network check).

## Contributing
See [CONTRIBUTING.md](CONTRIBUTING.md). Licence: MIT (see [LICENSE](LICENSE));
the MediaPipe model is Apache-2.0.

## Roadmap & known limitations
See [docs/roadmap.md](docs/roadmap.md). Key limitations today: macOS
on-device verification in progress; unsigned installers; no pointer,
drawing or custom gestures yet.
