"""Replaceable hand-tracker interface + MediaPipe implementation + mock."""
from abc import ABC, abstractmethod
from pathlib import Path
from .types import HandObservation, Landmark
class HandTracker(ABC):
    @abstractmethod
    def initialize(self)->None: ...
    @abstractmethod
    def detect(self, frame, timestamp:float)->list[HandObservation]: ...
    def get_landmarks(self): return self._last if hasattr(self,"_last") else []
    @abstractmethod
    def release(self)->None: ...
class MockHandTracker(HandTracker):
    """Scripted observations for tests / UI demo without a camera or model."""
    def __init__(self, script=None): self.script=list(script or []); self._last=[]; self.ready=False
    def initialize(self): self.ready=True
    def detect(self, frame, timestamp):
        self._last=[self.script.pop(0)] if self.script else []
        return self._last
    def release(self): self.ready=False; self._last=[]
class MediaPipeHandTracker(HandTracker):
    """MediaPipe Tasks HandLandmarker (Apache-2.0 code and model).

    Requires the `mediapipe` package and a local hand_landmarker.task model
    file (see models/README.md). No network access is made by this class;
    the model must already be on disk (bundled by the installer).
    """
    def __init__(self, model_path="models/hand_landmarker.task", num_hands=1,
                 min_confidence=0.5):
        self.model_path=Path(model_path); self.num_hands=num_hands
        self.min_confidence=min_confidence; self._landmarker=None; self._last=[]
    def initialize(self):
        if not self.model_path.exists():
            raise FileNotFoundError(
                f"Hand model not found at {self.model_path}. See models/README.md.")
        try:
            from mediapipe.tasks import python as mp_python
            from mediapipe.tasks.python import vision
        except ImportError as e:
            raise RuntimeError("mediapipe is not installed: pip install mediapipe") from e
        options=vision.HandLandmarkerOptions(
            base_options=mp_python.BaseOptions(model_asset_path=str(self.model_path)),
            running_mode=vision.RunningMode.VIDEO, num_hands=self.num_hands,
            min_hand_detection_confidence=self.min_confidence,
            min_hand_presence_confidence=self.min_confidence,
            min_tracking_confidence=self.min_confidence)
        self._landmarker=vision.HandLandmarker.create_from_options(options)
    def detect(self, frame, timestamp):
        if self._landmarker is None: raise RuntimeError("tracker not initialized")
        import mediapipe as mp
        # frame: RGB uint8 ndarray (camera manager converts BGR->RGB)
        image=mp.Image(image_format=mp.ImageFormat.SRGB, data=frame)
        result=self._landmarker.detect_for_video(image, int(timestamp*1000))
        out=[]
        for i,marks in enumerate(result.hand_landmarks or []):
            handed="Unknown"; conf=1.0
            if result.handedness and i < len(result.handedness) and result.handedness[i]:
                cat=result.handedness[i][0]; handed=cat.category_name; conf=float(cat.score)
            out.append(HandObservation(
                landmarks=tuple(Landmark(p.x,p.y,getattr(p,"z",0.0)) for p in marks),
                handedness=handed, confidence=conf, timestamp=timestamp))
        self._last=out; return out
    def release(self):
        if self._landmarker is not None:
            self._landmarker.close(); self._landmarker=None
        self._last=[]
