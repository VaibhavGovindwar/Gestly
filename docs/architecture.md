# Architecture
```mermaid
flowchart LR
  UI[Desktop UI - PySide6] --> LC[Lifecycle state machine]
  LC --> CAM[Camera manager]
  CAM --> HT[Hand tracker interface]
  HT --> MP[MediaPipe Hand Landmarker]
  HT --> GR[Gesture recognition]
  GR --> GV[Validator: confidence, cooldown, re-arm]
  GV --> AD[Action dispatcher - Lifecycle.handle_gesture]
  AD --> PA[Presentation adapter interface]
  PA --> WIN[Windows: PowerPoint COM]
  PA --> MAC[macOS: AppleScript]
  PA --> MOCK[Mock adapter - tests/demo]
  CFG[Configuration] --> LC
  CFG --> GR
  LC --> LOG[Logging/diagnostics - no frames or landmarks logged]
```
```mermaid
flowchart TD
  A[App start] --> B{Activation mode}
  B -->|automatic/both| C[Watch for slideshow]
  B -->|manual/both| D[Wait for hotkey]
  C -->|slideshow starts| E[Init camera + tracker]
  D -->|hotkey, show active| E
  D -->|hotkey, no show| F[Manual test preview, no commands, 5 min timeout]
  E --> G[Gesture tracking]
  G -->|slideshow ends| H[Release camera, back to watching]
  G -->|emergency stop| I[Release camera, auto-activation suspended]
  I -->|user re-enables| C
  F -->|timeout or hotkey| C
```
```mermaid
sequenceDiagram
  participant Cam as Camera
  participant HT as Hand tracker
  participant GE as Gesture engine
  participant LC as Lifecycle/validator
  participant PA as PowerPoint adapter
  participant UI as Desktop UI
  Cam->>HT: RGB frame
  HT->>GE: 21 landmarks + handedness + confidence
  GE->>LC: gesture (after smoothing/cooldown/re-arm)
  LC->>PA: next_slide() / previous_slide() / exit_slideshow()
  PA-->>LC: success/failure
  LC->>UI: last gesture + last action (no focus steal)
```
```mermaid
flowchart LR
  CORE[Shared core: gestures, lifecycle, config] --> W[Windows adapter: COM + tray + hotkey]
  CORE --> M[macOS adapter: AppleScript + menu bar + hotkey]
  W --> PPT1[PowerPoint for Windows]
  M --> PPT2[PowerPoint for Mac]
```
```mermaid
stateDiagram-v2
  [*] --> Idle
  Idle --> Watching: enabled
  Watching --> Active: slideshow starts (auto/both)
  Watching --> ManualTest: hotkey, no slideshow
  ManualTest --> Watching: timeout / hotkey
  Active --> Paused: open palm
  Paused --> Active: open palm
  Active --> Watching: slideshow ends / manual off
  Active --> EmergencyStopped: emergency stop
  Paused --> EmergencyStopped: emergency stop
  EmergencyStopped --> Watching: user re-enables
  Watching --> Idle: disabled
```
Component responsibilities mirror the code layout: `gestly/core`
(camera, tracking interface, gestures, lifecycle, config),
`gestly/integrations` (PowerPoint adapters), `gestly/desktop`
(PySide6 UI), `gestly/platform_hotkey.py`.
