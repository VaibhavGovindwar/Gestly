from dataclasses import dataclass
from enum import Enum
@dataclass(frozen=True)
class Landmark:
    x: float; y: float; z: float = 0.0
@dataclass(frozen=True)
class HandObservation:
    landmarks: tuple[Landmark, ...]
    handedness: str = "Unknown"   # Left / Right / Unknown (as reported by tracker)
    confidence: float = 1.0
    timestamp: float = 0.0
    def __post_init__(self):
        if len(self.landmarks) != 21:
            raise ValueError(f"expected 21 landmarks, got {len(self.landmarks)}")
    @property
    def centroid(self) -> Landmark:
        n=len(self.landmarks)
        return Landmark(sum(p.x for p in self.landmarks)/n, sum(p.y for p in self.landmarks)/n)
class Gesture(Enum):
    SWIPE_RIGHT="swipe_right"; SWIPE_LEFT="swipe_left"
    OPEN_PALM="open_palm"; CLOSED_FIST="closed_fist"; ONE_FINGER="one_finger"; TWO_FINGERS="two_fingers"; NONE="none"
class Action(Enum):
    NEXT_SLIDE="next_slide"; PREVIOUS_SLIDE="previous_slide"
    TOGGLE_PAUSE="toggle_pause"; EXIT_SLIDESHOW="exit_slideshow"; NONE="none"
