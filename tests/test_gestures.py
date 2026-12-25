import unittest
from gestly.core.config import Settings
from gestly.core.gesture_recognition import GestureEngine, classify_pose
from gestly.core.types import Gesture
from tests.helpers import hand
def show(engine, pose, t0=0.0, seconds=1.0):
    fired=[]
    for i in range(int(seconds/0.1)+1):
        g=engine.update(hand(pose=pose), t0+i*0.1)
        if g is not Gesture.NONE: fired.append(g)
    return fired
class TestGestures(unittest.TestCase):
    def test_two_fingers_next_one_finger_previous(self):
        self.assertEqual(show(GestureEngine(Settings()),"neutral"),[Gesture.SWIPE_RIGHT])
        self.assertEqual(show(GestureEngine(Settings()),"one"),[Gesture.SWIPE_LEFT])
    def test_fires_once_until_released_then_again(self):
        e=GestureEngine(Settings())
        self.assertEqual(show(e,"neutral",0,2.0),[Gesture.SWIPE_RIGHT])  # held: once
        e.update(None,2.1)  # lower hand = release/re-arm
        self.assertEqual(show(e,"neutral",2.2,1.0),[Gesture.SWIPE_RIGHT])
    def test_brief_flash_rejected(self):
        e=GestureEngine(Settings())
        self.assertEqual(e.update(hand(pose="neutral"),0.0),Gesture.NONE)
        self.assertEqual(e.update(None,0.1),Gesture.NONE)
    def test_low_confidence_rejected(self):
        e=GestureEngine(Settings())
        for i in range(10):
            self.assertEqual(e.update(hand(confidence=0.2),i*0.1),Gesture.NONE)
    def test_pose_classification(self):
        self.assertEqual(classify_pose(hand(pose="open")),Gesture.OPEN_PALM)
        self.assertEqual(classify_pose(hand(pose="fist")),Gesture.CLOSED_FIST)
        self.assertEqual(classify_pose(hand(pose="neutral")),Gesture.TWO_FINGERS)
        self.assertEqual(classify_pose(hand(pose="one")),Gesture.ONE_FINGER)
    def test_open_palm_hold_fires_once(self):
        self.assertEqual(show(GestureEngine(Settings()),"open",0,2.0),[Gesture.OPEN_PALM])
    def test_fist_needs_full_hold_and_cancels_on_release(self):
        e=GestureEngine(Settings())
        for i in range(10):
            self.assertEqual(e.update(hand(pose="fist"),i*0.1),Gesture.NONE)
        self.assertGreater(e.fist_progress,0)
        e.update(hand(pose="open"),1.0)
        self.assertEqual(e.fist_progress,0.0)
        self.assertIn(Gesture.CLOSED_FIST,show(e,"fist",1.1,2.0))
    def test_exit_gesture_can_be_disabled(self):
        s=Settings(); s.exit_gesture_enabled=False
        self.assertNotIn(Gesture.CLOSED_FIST,show(GestureEngine(s),"fist",0,3.0))
if __name__=="__main__": unittest.main()
