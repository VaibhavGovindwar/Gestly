import unittest
from gestly.core.config import Settings
from gestly.core.gesture_recognition import GestureEngine
from gestly.core.types import Gesture
from tests.helpers import hand
class TestCooldown(unittest.TestCase):
    def test_cooldown_and_release_rearm(self):
        e=GestureEngine(Settings(cooldown_seconds=1.0))
        fired=[e.update(hand(pose="neutral"),i*0.1) for i in range(6)]
        self.assertIn(Gesture.SWIPE_RIGHT,fired)          # fires ~0.4s
        e.update(None,0.6)                                  # release
        fired=[e.update(hand(pose="neutral"),0.7+i*0.1) for i in range(5)]
        self.assertNotIn(Gesture.SWIPE_RIGHT,fired)         # inside cooldown
        e.update(None,1.3)
        fired=[e.update(hand(pose="neutral"),1.6+i*0.1) for i in range(6)]
        self.assertIn(Gesture.SWIPE_RIGHT,fired)            # after cooldown
if __name__=="__main__": unittest.main()
