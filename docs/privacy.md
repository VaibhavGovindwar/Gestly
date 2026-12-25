# Privacy
What the code in this repository does:
- Camera frames are processed in memory on the local machine and are
  never written to disk, recorded, or uploaded.
- No account, no telemetry, no analytics, no cloud processing.
- Gestly's own code imports no networking modules
  (`scripts/check_no_network.py` enforces this).
- The hand model is a local file bundled by the installer; the app does
  not download anything at runtime.
- Camera runs only while a slideshow is active (auto mode), during manual
  test, or not at all; emergency stop releases it immediately. The
  dashboard and tray show camera state.
What has **not** been tested yet: network behaviour of the packaged
Windows/macOS builds under a traffic monitor, and third-party library
behaviour inside those packages. Until that is done on real machines, we
do not claim "zero network activity" for packaged builds.
