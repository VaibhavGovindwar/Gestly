"""Entry point: `python -m gestly.app.main [--demo]`."""
import argparse, os, sys
def _chdir_to_resources():
    """Frozen (PyInstaller) builds: relative models/config/assets live next
    to the exe / in _MEIPASS, not in the user's current folder."""
    base=getattr(sys,"_MEIPASS",None) or (
        os.path.dirname(sys.executable) if getattr(sys,"frozen",False) else None)
    if base and os.path.isdir(base): os.chdir(base)
def main(argv=None):
    _chdir_to_resources()
    ap=argparse.ArgumentParser(prog="gestly")
    ap.add_argument("--selftest",action="store_true",
                    help="import native deps, load model, detect blank frame, exit")
    ap.add_argument("--demo",action="store_true",
                    help="mock PowerPoint + mock tracker (no camera/model needed)")
    args=ap.parse_args(argv)
    if args.selftest:
        try:
            import mediapipe, matplotlib, cv2, numpy, PIL  # noqa
            from ..core.hand_tracking import MediaPipeHandTracker
            t=MediaPipeHandTracker(model_path="models/hand_landmarker.task")
            t.initialize()
            obs=t.detect(numpy.zeros((480,640,3),dtype=numpy.uint8),0.0)
            t.release()
            print(f"SELFTEST PASS mediapipe={mediapipe.__version__} "
                  f"numpy={numpy.__version__} cv2={cv2.__version__} obs={len(obs)}")
            return 0
        except Exception as e:
            print(f"SELFTEST FAIL: {type(e).__name__}: {e}")
            return 1
    from PySide6.QtWidgets import QApplication
    from ..desktop.main_window import MainWindow
    from ..core.config import Settings
    from ..platform_hotkey import HotkeyManager
    import time
    if sys.platform=="win32":
        try:
            import ctypes
            ctypes.windll.shell32.SetCurrentProcessExplicitAppUserModelID("Vaibhav.Gestly.1.2.1")
        except Exception: pass
    app=QApplication(sys.argv[:1]); app.setApplicationName("Gestly")
    from PySide6.QtGui import QIcon
    for _c in [os.path.join(getattr(sys,"_MEIPASS",""),"assets","icon-256.png"),
               os.path.join(os.getcwd(),"assets","icon-256.png")]:
        if _c and os.path.exists(_c): app.setWindowIcon(QIcon(_c)); break
    settings=Settings.load("config/settings.json")
    window=MainWindow(settings=settings,demo=args.demo); window.show()
    hotkey=HotkeyManager(settings,lambda:(window.lifecycle.toggle_manual(time.time()),
                                          window._sync_camera(),window._refresh()))
    if not hotkey.start():
        print("Global hotkey unavailable (install pynput; on macOS grant "
              "Accessibility/Input Monitoring permission).",file=sys.stderr)
    code=app.exec(); hotkey.stop(); return code
if __name__=="__main__":
    raise SystemExit(main())
