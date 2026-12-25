# PyInstaller spec for Gestly (macOS). Build ON a Mac: pyinstaller gestly-mac.spec
# Produces dist/Gestly.app with camera + Automation permission descriptions.
import os
datas = [("assets", "assets"), ("config", "config")]
if os.path.exists("models/hand_landmarker.task"):
    datas.append(("models/hand_landmarker.task", "models"))
else:
    print("WARNING: models/hand_landmarker.task missing")
a = Analysis(["app/main.py"], pathex=["."], binaries=[], datas=datas,
             hiddenimports=["pynput.keyboard._darwin",
                            "mediapipe.tasks.python.vision"],
             hookspath=[], runtime_hooks=[], excludes=["tkinter"], noarchive=False)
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
