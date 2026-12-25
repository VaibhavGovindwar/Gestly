"""Global hotkey via pynput (optional dependency).

Defaults avoid known system conflicts: Win+Shift+G is Windows Game Bar's
shortcut family, so Windows defaults to Ctrl+Alt+Shift+G; macOS uses
Control+Option+G. Both are configurable in Settings.
"""
import sys
class HotkeyManager:
    def __init__(self, settings, callback):
        self.settings=settings; self.callback=callback; self._listener=None
    @property
    def combo(self):
        return self.settings.hotkey_macos if sys.platform=="darwin" else self.settings.hotkey_windows
    def start(self)->bool:
        try:
            from pynput import keyboard
        except ImportError:
            return False
        try:
            self._listener=keyboard.GlobalHotKeys({self.combo:self.callback})
            self._listener.start(); return True
        except Exception:
            self._listener=None; return False
    def stop(self):
        if self._listener is not None:
            self._listener.stop(); self._listener=None
