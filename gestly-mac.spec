# PyInstaller spec for Gestly (macOS). Build ON a Mac: pyinstaller gestly-mac.spec
# Produces dist/Gestly.app with camera + Automation permission descriptions.
import os
from PyInstaller.utils.hooks import collect_all
datas = [("assets", "assets"), ("config", "config")]
if os.path.exists("models/hand_landmarker.task"):
    datas.append(("models/hand_landmarker.task", "models"))
else:
    print("WARNING: models/hand_landmarker.task missing")
binaries=[]; hiddenimports=["pynput.keyboard._darwin"]
# MediaPipe is imported lazily; collect it and its dependency chain fully
# (Windows releases failed one missing module at a time without this).
for _pkg in ("mediapipe","matplotlib","PIL","cv2"):
    _d,_b,_h=collect_all(_pkg)
    datas+=_d; binaries+=_b; hiddenimports+=_h
a = Analysis(["app/main.py"], pathex=["."], binaries=binaries, datas=datas,
             hiddenimports=hiddenimports,
             hookspath=[], runtime_hooks=[],
             excludes=["tkinter","tensorflow","sounddevice"], noarchive=False)
pyz = PYZ(a.pure)
exe = EXE(pyz, a.scripts, [], exclude_binaries=True, name="Gestly",
          debug=False, strip=False, upx=False, console=False,
          icon="assets/gestly.icns")
coll = COLLECT(exe, a.binaries, a.datas, strip=False, upx=False, name="Gestly")
app = BUNDLE(coll, name="Gestly.app", icon="assets/gestly.icns",
             bundle_identifier="com.vaibhav.gestly",
             info_plist={
                 "NSCameraUsageDescription":
                     "Gestly uses the camera locally to detect hand gestures. "
                     "No video is recorded or uploaded.",
                 "NSAppleEventsUsageDescription":
                     "Gestly controls your PowerPoint slideshow "
                     "(next/previous/exit) with hand gestures.",
                 "LSMinimumSystemVersion": "12.0",
             })
