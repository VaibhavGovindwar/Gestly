"""Windows PowerPoint adapter via COM (pywin32).

Key safety choices:
* `win32com.client.GetActiveObject` attaches to an already-running
  PowerPoint only -- unlike Dispatch it does not launch PowerPoint.
* Every public call CoInitialize/CoUninitialize on the calling thread, so
  the adapter is safe to call from the UI or a worker thread.
* Exit calls SlideShowView.Exit(); it never calls Application.Quit().
Status: implemented, NOT yet verified on Windows (see PROJECT_STATUS.md).
"""
import sys
from .base import PresentationAdapter
class WindowsPowerPointAdapter(PresentationAdapter):
    def __init__(self):
        if sys.platform!="win32":
            raise RuntimeError("WindowsPowerPointAdapter requires Windows")
    def _app(self):
        import pythoncom, win32com.client
        pythoncom.CoInitialize()
        try:
            return win32com.client.GetActiveObject("PowerPoint.Application")
        except Exception:
            return None  # PowerPoint not running; do not launch it
    def _view(self):
        app=self._app()
        if app is None: return None
        try:
            if app.SlideShowWindows.Count==0: return None
            return app.SlideShowWindows(1).View
        except Exception:
            return None
    def _call(self, method):
        import pythoncom
        try:
            view=self._view()
            if view is None: return False
            getattr(view, method)(); return True
        except Exception:
            return False
        finally:
            try: pythoncom.CoUninitialize()
            except Exception: pass
    def is_slideshow_active(self):
        import pythoncom
        try: return self._view() is not None
        finally:
            try: pythoncom.CoUninitialize()
            except Exception: pass
    def next_slide(self): return self._call("Next")
    def previous_slide(self): return self._call("Previous")
    def exit_slideshow(self): return self._call("Exit")
