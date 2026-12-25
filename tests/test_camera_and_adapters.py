import unittest
from gestly.core.camera_manager import CameraManager, MockCapture, CameraError
from gestly.integrations.base import MockPresentationAdapter
from gestly.integrations.powerpoint_macos import MacOSPowerPointAdapter
class TestCamera(unittest.TestCase):
    def test_open_read_release(self):
        cap=MockCapture(frames=["f1","f2"])
        cam=CameraManager(capture_factory=lambda i: cap)
        cam.open(); self.assertTrue(cam.is_open)
        self.assertEqual(cam.read_rgb(),"f1"); cam.release()
        self.assertFalse(cam.is_open); self.assertTrue(cap.released)
    def test_unavailable_camera_raises(self):
        class Dead(MockCapture):
            def isOpened(self): return False
        cam=CameraManager(capture_factory=lambda i: Dead())
        with self.assertRaises(CameraError): cam.open()
class TestMacAdapterScripting(unittest.TestCase):
    def test_does_not_launch_or_quit(self):
        scripts=[]
        def runner(s):
            scripts.append(s)
            return "true" if "is running" in s else "ok"
        a=MacOSPowerPointAdapter(runner=runner)
        self.assertTrue(a.next_slide()); self.assertTrue(a.exit_slideshow())
        joined=" ".join(scripts)
        self.assertIn("is running",joined); self.assertNotIn("quit",joined)
        self.assertNotIn("activate",joined)
    def test_not_running_returns_false(self):
        a=MacOSPowerPointAdapter(runner=lambda s: "false")
        self.assertFalse(a.is_slideshow_active()); self.assertFalse(a.next_slide())
class TestMockAdapter(unittest.TestCase):
    def test_exit_only_when_active(self):
        a=MockPresentationAdapter(active=False)
        self.assertFalse(a.exit_slideshow())
        a.active=True; self.assertTrue(a.exit_slideshow()); self.assertFalse(a.active)
if __name__=="__main__": unittest.main()
