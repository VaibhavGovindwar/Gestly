import unittest
from gestly.core.config import Settings
from gestly.core.lifecycle import Lifecycle, State
from gestly.core.types import Gesture, Action
from gestly.integrations.base import MockPresentationAdapter
class TestLifecycle(unittest.TestCase):
    def setUp(self):
        self.adapter=MockPresentationAdapter(active=False)
        self.lc=Lifecycle(Settings(),self.adapter)
    def test_no_camera_until_slideshow(self):
        self.lc.poll_slideshow(0); self.assertFalse(self.lc.camera_should_run)
        self.adapter.active=True; self.lc.poll_slideshow(1)
        self.assertEqual(self.lc.state,State.ACTIVE); self.assertTrue(self.lc.camera_should_run)
        self.adapter.active=False; self.lc.poll_slideshow(2); self.lc.poll_slideshow(5)  # 2s debounce
        self.assertFalse(self.lc.camera_should_run)
    def test_manual_only_mode_ignores_slideshow(self):
        lc=Lifecycle(Settings(activation_mode="manual"),self.adapter)
        self.adapter.active=True; lc.poll_slideshow(0)
        self.assertNotEqual(lc.state,State.ACTIVE)
    def test_manual_disable_sticks_for_show(self):
        self.adapter.active=True; self.lc.poll_slideshow(0)
        self.lc.toggle_manual(1); self.assertFalse(self.lc.camera_should_run)
        self.lc.poll_slideshow(2); self.assertFalse(self.lc.camera_should_run)
        self.adapter.active=False; self.lc.poll_slideshow(3); self.lc.poll_slideshow(6)
        self.adapter.active=True; self.lc.poll_slideshow(7)
        self.assertEqual(self.lc.state,State.ACTIVE)
    def test_manual_test_never_sends_commands_and_times_out(self):
        self.lc.toggle_manual(0)
        self.assertEqual(self.lc.state,State.MANUAL_TEST)
        self.assertEqual(self.lc.handle_gesture(Gesture.SWIPE_RIGHT),Action.NONE)
        self.assertEqual(self.adapter.calls,[])
        self.lc.poll_slideshow(301); self.assertNotEqual(self.lc.state,State.MANUAL_TEST)
    def test_emergency_stop_suspends_auto_until_reenabled(self):
        self.lc.emergency_stop()
        self.adapter.active=True; self.lc.poll_slideshow(0)
        self.assertEqual(self.lc.state,State.EMERGENCY_STOPPED)
        self.assertFalse(self.lc.camera_should_run)
        self.lc.reenable(); self.assertEqual(self.lc.state,State.ACTIVE)
    def test_gestures_dispatch_and_pause(self):
        self.adapter.active=True; self.lc.poll_slideshow(0)
        self.assertEqual(self.lc.handle_gesture(Gesture.SWIPE_RIGHT),Action.NEXT_SLIDE)
        self.assertEqual(self.lc.handle_gesture(Gesture.SWIPE_LEFT),Action.PREVIOUS_SLIDE)
        self.lc.handle_gesture(Gesture.OPEN_PALM)
        self.assertEqual(self.lc.state,State.PAUSED)
        self.assertEqual(self.lc.handle_gesture(Gesture.SWIPE_RIGHT),Action.NONE)
        self.lc.handle_gesture(Gesture.OPEN_PALM)
        self.assertEqual(self.lc.handle_gesture(Gesture.CLOSED_FIST),Action.EXIT_SLIDESHOW)
        self.assertEqual(self.adapter.calls,["next","previous","exit"])
if __name__=="__main__": unittest.main()
