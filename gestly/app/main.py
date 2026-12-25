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
    ap.add_argument("--demo",action="store_true",
                    help="mock PowerPoint + mock tracker (no camera/model needed)")
    args=ap.parse_args(argv)
    from PySide6.QtWidgets import QApplication
    from ..desktop.main_window import MainWindow
    from ..core.config import Settings
    from ..platform_hotkey import HotkeyManager
    import time
    app=QApplication(sys.argv[:1]); app.setApplicationName("Gestly")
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
