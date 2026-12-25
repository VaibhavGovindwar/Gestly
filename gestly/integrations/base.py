from abc import ABC, abstractmethod
class PresentationAdapter(ABC):
    """One adapter per presentation app / OS. Never launches the app."""
    @abstractmethod
    def is_slideshow_active(self)->bool: ...
    @abstractmethod
    def next_slide(self)->bool: ...
    @abstractmethod
    def previous_slide(self)->bool: ...
    @abstractmethod
    def exit_slideshow(self)->bool:
        """Exit slideshow mode only. Must never quit the presentation app."""
class MockPresentationAdapter(PresentationAdapter):
    def __init__(self, active=False): self.active=active; self.calls=[]; self.slide=1
    def is_slideshow_active(self): return self.active
    def next_slide(self):
        if not self.active: return False
        self.calls.append("next"); self.slide+=1; return True
    def previous_slide(self):
        if not self.active: return False
        self.calls.append("previous"); self.slide=max(1,self.slide-1); return True
    def exit_slideshow(self):
        if not self.active: return False
        self.calls.append("exit"); self.active=False; return True
