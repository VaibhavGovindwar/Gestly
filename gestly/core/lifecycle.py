"""Session lifecycle / activation state machine (pure logic, fully tested)."""
from enum import Enum, auto
from .config import Settings
from .types import Gesture, Action
class State(Enum):
    IDLE=auto(); WATCHING=auto(); ACTIVE=auto(); PAUSED=auto()
    MANUAL_TEST=auto(); EMERGENCY_STOPPED=auto()
class Lifecycle:
    """Owns *when* the camera may run and *whether* commands may be sent.

    Invariants:
    * camera runs only in ACTIVE / PAUSED / MANUAL_TEST;
    * commands are sent only in ACTIVE with a live slideshow;
    * manually disabling during a slideshow sticks until that show ends;
    * emergency stop suspends automatic activation until re-enabled;
    * manual test mode (no slideshow) never sends commands and times out.
    """
    def __init__(self, settings:Settings, adapter):
        self.s=settings; self.adapter=adapter
        self.state=State.WATCHING if settings.enabled else State.IDLE
        self._slideshow=False; self._manual_off_for_show=False
        self._manual_started=None; self.last_gesture=Gesture.NONE; self.last_action=Action.NONE
        self._false_since=None
    @property
    def camera_should_run(self): return self.state in (State.ACTIVE,State.PAUSED,State.MANUAL_TEST)
    @property
    def commands_allowed(self): return self.state is State.ACTIVE and self._slideshow
    def poll_slideshow(self, now:float, active=None):
        if active is None: active=bool(self.adapter.is_slideshow_active())
        # Debounce: COM polling can flicker False for a poll or two while
        # PowerPoint is busy; only end the session after 2s of False.
        if active:
            self._false_since=None
            if not self._slideshow: self._on_show_start(now)
            self._slideshow=True
        elif self._slideshow:
            if self._false_since is None: self._false_since=now
            elif now-self._false_since>=2.0:
                self._on_show_end(now); self._slideshow=False; self._false_since=None
        if (self.state is State.MANUAL_TEST and self._manual_started is not None
                and now-self._manual_started >= self.s.manual_idle_timeout_seconds):
            self.state=State.WATCHING if self.s.enabled else State.IDLE
            self._manual_started=None
        return self.state
    def _on_show_start(self, now):
        self._manual_off_for_show=False
        if (self.s.enabled and self.s.activation_mode in ("automatic","both")
                and self.state is not State.EMERGENCY_STOPPED):
            self.state=State.ACTIVE
    def _on_show_end(self, now):
        self._manual_off_for_show=False; self._manual_started=None
        if self.state in (State.ACTIVE,State.PAUSED):
            self.state=State.WATCHING if self.s.enabled else State.IDLE
    def toggle_manual(self, now:float):
        """Global-hotkey / Start-Stop button."""
        if self.state is State.EMERGENCY_STOPPED:
            return self.state  # must explicitly re-enable first
        if self.state in (State.ACTIVE,State.PAUSED):
            self.state=State.WATCHING
            if self._slideshow: self._manual_off_for_show=True
        elif self.state is State.MANUAL_TEST:
            self.state=State.WATCHING if self.s.enabled else State.IDLE
            self._manual_started=None
        else:
            if self._slideshow: self.state=State.ACTIVE; self._manual_off_for_show=False
            else: self.state=State.MANUAL_TEST; self._manual_started=now
        return self.state
    def emergency_stop(self):
        self.state=State.EMERGENCY_STOPPED; self._manual_started=None
        return self.state
    def reenable(self):
        if self.state is State.EMERGENCY_STOPPED:
            self.s.enabled=True
            self.state=State.ACTIVE if (self._slideshow and self.s.activation_mode in ("automatic","both")) else State.WATCHING
        return self.state
    def handle_gesture(self, gesture:Gesture)->Action:
        if gesture is Gesture.NONE: return Action.NONE
        self.last_gesture=gesture
        if not self.s.enabled_gestures.get(gesture.value,True): return Action.NONE
        action=Action(self.s.gesture_map.get(gesture.value,"none"))
        if action is Action.TOGGLE_PAUSE:
            if self.state is State.ACTIVE: self.state=State.PAUSED
            elif self.state is State.PAUSED: self.state=State.ACTIVE
            else: return Action.NONE
            self.last_action=action; return action
        if not self.commands_allowed: return Action.NONE
        ok=False
        if action is Action.NEXT_SLIDE: ok=self.adapter.next_slide()
        elif action is Action.PREVIOUS_SLIDE: ok=self.adapter.previous_slide()
        elif action is Action.EXIT_SLIDESHOW: ok=self.adapter.exit_slideshow()
        if ok: self.last_action=action; return action
        return Action.NONE
