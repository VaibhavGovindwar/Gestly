# PyInstaller spec for Gestly (Windows). Build: pyinstaller gestly.spec --noconfirm
# Produces dist/Gestly/Gestly.exe (onedir, windowed, Gestly icon).
import os
from PyInstaller.utils.hooks import collect_all
datas = [("assets", "assets"), ("config", "config")]
binaries = []
hiddenimports = ["win32com.client", "pythoncom", "pynput.keyboard._win32"]
# MediaPipe is imported lazily, so collect it fully or the exe lacks it.
mp_datas, mp_binaries, mp_hidden = collect_all("mediapipe")
datas += mp_datas
binaries += mp_binaries
hiddenimports += mp_hidden
if os.path.exists("models/hand_landmarker.task"):
    datas.append(("models/hand_landmarker.task", "models"))
else:
    print("WARNING: models/hand_landmarker.task missing - installer will lack the hand model")
a = Analysis(
    ["app/main.py"], pathex=["."], binaries=binaries, datas=datas,
    hiddenimports=hiddenimports,
    hookspath=[], runtime_hooks=[], excludes=["tkinter","matplotlib","tensorflow","sounddevice"], noarchive=False)
pyz = PYZ(a.pure)
exe = EXE(pyz, a.scripts, [], exclude_binaries=True, name="Gestly",
          debug=False, strip=False, upx=False, console=False,
          icon="assets/gestly.ico")
coll = COLLECT(exe, a.binaries, a.datas, strip=False, upx=False, name="Gestly")
