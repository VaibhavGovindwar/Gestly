"""macOS PowerPoint adapter via AppleScript (osascript).

* `application "Microsoft PowerPoint" is running` does not launch it.
* Navigation uses the slide show view commands from PowerPoint's
  AppleScript dictionary: `go to next slide`, `go to previous slide`,
  `exit slide show`. PowerPoint is never quit.
* First use triggers the macOS Automation permission prompt; if denied,
  osascript fails and we return False so the UI can explain the fix
  (System Settings > Privacy & Security > Automation).
Status: implemented, NOT yet verified on macOS (see PROJECT_STATUS.md).
"""
import subprocess, sys
from .base import PresentationAdapter
APP="Microsoft PowerPoint"
def _run(script:str)->str|None:
    try:
        r=subprocess.run(["osascript","-e",script],capture_output=True,text=True,timeout=5)
    except (OSError, subprocess.TimeoutExpired):
        return None
    return r.stdout.strip() if r.returncode==0 else None
class MacOSPowerPointAdapter(PresentationAdapter):
    def __init__(self, runner=_run):
        if sys.platform!="darwin" and runner is _run:
            raise RuntimeError("MacOSPowerPointAdapter requires macOS")
        self._run=runner
    def _is_running(self)->bool:
        return self._run(f'application "{APP}" is running')=="true"
    def _view_script(self, command:str)->bool:
        if not self._is_running(): return False
        script=(f'tell application "{APP}"\n'
                f'  if not (exists slide show window of active presentation) then return "no"\n'
                f'  {command} slide show view of slide show window of active presentation\n'
                f'  return "ok"\nend tell')
        return self._run(script)=="ok"
    def is_slideshow_active(self)->bool:
        if not self._is_running(): return False
        script=(f'tell application "{APP}" to return '
                f'(exists slide show window of active presentation) as text')
        return self._run(script)=="true"
    def next_slide(self): return self._view_script("go to next slide")
    def previous_slide(self): return self._view_script("go to previous slide")
    def exit_slideshow(self): return self._view_script("exit slide show")
