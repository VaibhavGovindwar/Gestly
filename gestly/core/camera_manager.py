"""Camera capture. OpenCV is imported lazily so core tests need no camera."""
import sys
class CameraError(RuntimeError): pass
class CameraManager:
    def __init__(self, index=0, width=640, height=480, capture_factory=None):
        self.index=index; self.width=width; self.height=height
        self._factory=capture_factory; self._cap=None
    @property
    def is_open(self): return self._cap is not None
    def open(self):
        if self._cap is not None: return
        if self._factory is not None:
            self._cap=self._factory(self.index)
        else:
            try: import cv2
            except ImportError as e: raise CameraError("opencv-python is not installed") from e
            # On Windows the default MSMF backend fails on some webcams;
            # fall back to DirectShow, then Media Foundation explicitly.
            backends=[None]
            if sys.platform=="win32":
                backends=[cv2.CAP_DSHOW, cv2.CAP_MSMF, None]
            self._cap=None
            for backend in backends:
                cap=(cv2.VideoCapture(self.index) if backend is None
                     else cv2.VideoCapture(self.index, backend))
                if cap.isOpened():
                    ok,_=cap.read()
                    if ok:
                        self._cap=cap; break
                cap.release()
            if self._cap is None:
                raise CameraError(f"Camera {self.index} could not be opened "
                                  "(unavailable, in use, or permission denied). "
                                  "Try scripts/camera_test.py")
            self._cap.set(cv2.CAP_PROP_FRAME_WIDTH,self.width)
            self._cap.set(cv2.CAP_PROP_FRAME_HEIGHT,self.height)
        if hasattr(self._cap,"isOpened") and not self._cap.isOpened():
            self._cap=None
            raise CameraError(f"Camera {self.index} could not be opened "
                              "(unavailable or permission denied)")
    def read_rgb(self):
        """Return an RGB frame or None. Mock captures may return frames as-is."""
        if self._cap is None: raise CameraError("camera is not open")
        ok, frame=self._cap.read()
        if not ok or frame is None: return None
        if self._factory is None:
            import cv2; frame=cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        return frame
    def release(self):
        if self._cap is not None:
            try: self._cap.release()
            finally: self._cap=None
class MockCapture:
    def __init__(self, frames=None): self.frames=list(frames or []); self.released=False
    def isOpened(self): return not self.released
    def read(self): return (True,self.frames.pop(0)) if self.frames else (False,None)
    def release(self): self.released=True
