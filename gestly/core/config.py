import json
from dataclasses import dataclass, asdict, field
from pathlib import Path
@dataclass
class Settings:
    activation_mode: str = "both"          # automatic | manual | both
    enabled: bool = True
    camera_index: int = 0
    sensitivity: float = 1.0               # >1 = easier swipe
    swipe_distance: float = 0.10           # normalised frame width
    swipe_max_seconds: float = 0.8
    cooldown_seconds: float = 1.0
    static_hold_seconds: float = 0.4
    fist_hold_seconds: float = 1.5
    min_confidence: float = 0.5
    manual_idle_timeout_seconds: float = 300.0
    exit_gesture_enabled: bool = True
    show_notch: bool = True
    theme: str = "system"
    start_at_login: bool = False
    hotkey_windows: str = "<ctrl>+<alt>+<shift>+g"
    hotkey_macos: str = "<ctrl>+<alt>+g"   # Control+Option+G
    gesture_map: dict = field(default_factory=lambda: {
        "swipe_right":"next_slide","swipe_left":"previous_slide",
        "open_palm":"toggle_pause","closed_fist":"exit_slideshow"})
    enabled_gestures: dict = field(default_factory=lambda: {
        "swipe_right":True,"swipe_left":True,"open_palm":True,"closed_fist":True})
    def validate(self):
        if self.activation_mode not in ("automatic","manual","both"):
            raise ValueError("activation_mode must be automatic, manual or both")
        if not 0.2 <= self.sensitivity <= 3.0: raise ValueError("sensitivity out of range")
        if self.cooldown_seconds < 0: raise ValueError("cooldown must be >= 0")
        return self
    @classmethod
    def load(cls, path):
        p=Path(path)
        if not p.exists(): return cls()
        data=json.loads(p.read_text()); known={k:v for k,v in data.items() if k in cls.__dataclass_fields__}
        return cls(**known).validate()
    def save(self, path):
        p=Path(path); p.parent.mkdir(parents=True,exist_ok=True)
        p.write_text(json.dumps(asdict(self),indent=2))
