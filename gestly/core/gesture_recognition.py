"""Pure, testable gesture engine. No camera, OS or UI imports."""
import math
from collections import deque
from .types import Gesture, HandObservation, Landmark
from .config import Settings

# MediaPipe / RTMPose / OpenPose all use this 21-point ordering.
FINGERS = {"thumb":(1,2,3,4),"index":(5,6,7,8),"middle":(9,10,11,12),
           "ring":(13,14,15,16),"pinky":(17,18,19,20)}
def _d(a:Landmark,b:Landmark)->float: return math.hypot(a.x-b.x,a.y-b.y)
def finger_extended(lm, ids)->bool:
    """Tip farther from wrist than its PIP joint (with margin) => extended."""
    wrist=lm[0]; pip, tip = lm[ids[1]], lm[ids[3]]
    return _d(tip,wrist) > _d(pip,wrist)*1.15
def classify_pose(obs:HandObservation)->Gesture:
    lm=obs.landmarks
    ext={name:finger_extended(lm,ids) for name,ids in FINGERS.items() if name!="thumb"}
    if all(ext.values()): return Gesture.OPEN_PALM
    if not any(ext.values()): return Gesture.CLOSED_FIST
    # Navigation poses (either hand): two fingers = next, one = previous.
    if ext["index"] and ext["middle"] and not ext["ring"] and not ext["pinky"]:
        return Gesture.TWO_FINGERS
    if ext["index"] and not ext["middle"] and not ext["ring"] and not ext["pinky"]:
        return Gesture.ONE_FINGER
    return Gesture.NONE

class GestureEngine:
    """Swipe + static-pose recognition with smoothing, cooldown and re-arming.

    Rules that prevent accidental triggers:
    * confidence below settings.min_confidence is rejected;
    * a swipe needs >= swipe_distance/sensitivity horizontal travel within
      swipe_max_seconds, mostly-horizontal motion, then a cooldown AND the
      hand must slow / leave the swipe zone (neutral) before re-arming;
    * open palm must be held static_hold_seconds, fist fist_hold_seconds
      (the caller shows a countdown from `fist_progress`);
    * each static pose fires once until the pose is released.
    """
    def __init__(self, settings:Settings|None=None):
        self.s=settings or Settings()
        self._hist=deque()          # (t, x, y) smoothed centroid
        self._smooth=None; self._last_raw=None
        self._cooldown_until=0.0
        self._armed=True
        self._pose=Gesture.NONE; self._pose_since=None; self._pose_fired=False
        self.fist_progress=0.0      # 0..1 for the exit countdown UI
        self._anchor=None           # (x,y,t) centre start of a two-finger swipe
        self.last_gesture=Gesture.NONE
    def reset(self):
        self._hist.clear(); self._smooth=None; self._armed=True
        self._pose=Gesture.NONE; self._pose_since=None; self._pose_fired=False
        self.fist_progress=0.0; self._anchor=None
    def update(self, obs:HandObservation|None, now:float)->Gesture:
        if obs is None or obs.confidence < self.s.min_confidence:
            self._pose=Gesture.NONE; self._pose_since=None; self._pose_fired=False
            self.fist_progress=0.0; self._hist.clear(); self._smooth=None
            return Gesture.NONE
        c=obs.centroid
        if self._last_raw is not None and abs(c.x-self._last_raw)>0.15:
            self._hist.clear(); self._smooth=None  # re-entry, not a swipe
        self._last_raw=c.x
        # temporal smoothing (EMA)
        if self._smooth is None: self._smooth=(c.x,c.y)
        else:
            a=0.65; self._smooth=(a*c.x+(1-a)*self._smooth[0], a*c.y+(1-a)*self._smooth[1])
        x,y=self._smooth
        # hand re-entering frame far from last position = new track, not a swipe
        if self._hist and abs(x-self._hist[-1][1])>0.15:
            self._hist.clear()
        self._hist.append((now,x,y))
        while self._hist and now-self._hist[0][0] > max(self.s.swipe_max_seconds,1.0):
            self._hist.popleft()
        # --- static poses (checked first; a held fist/palm is not a swipe)
        pose=classify_pose(obs)
        if pose in (Gesture.OPEN_PALM, Gesture.CLOSED_FIST, Gesture.ONE_FINGER, Gesture.TWO_FINGERS):
            if pose is Gesture.CLOSED_FIST and not self.s.exit_gesture_enabled:
                pose=Gesture.NONE
            else:
                if self._pose is not pose:
                    self._pose=pose; self._pose_since=now; self._pose_fired=False
                held=now-(self._pose_since if self._pose_since is not None else now)
                need=self.s.fist_hold_seconds if pose is Gesture.CLOSED_FIST else self.s.static_hold_seconds
                self.fist_progress=min(1.0, held/need) if pose is Gesture.CLOSED_FIST else 0.0
                # hand must be roughly still for a static pose
                still = len(self._hist)<2 or abs(x-self._hist[0][1])<0.08
                # Finger poses trigger on show (brief hold), movement or not;
                # palm/fist must be held still.
                if pose in (Gesture.ONE_FINGER, Gesture.TWO_FINGERS):
                    still=True
                if still and held>=need and not self._pose_fired and now>=self._cooldown_until:
                    self._pose_fired=True; self._cooldown_until=now+self.s.cooldown_seconds
                    result={Gesture.TWO_FINGERS:Gesture.SWIPE_RIGHT,
                            Gesture.ONE_FINGER:Gesture.SWIPE_LEFT}.get(pose,pose)
                    if not self.s.enabled_gestures.get(result.value,True):
                        return Gesture.NONE
                    self.last_gesture=result; return result
                return Gesture.NONE
        self._pose=Gesture.NONE; self._pose_since=None; self._pose_fired=False
        self.fist_progress=0.0
        return Gesture.NONE
        centre = 0.35 <= x <= 0.65
        if not self._armed:
            if centre:  # back at centre = re-armed for the next swipe
                self._armed=True; self._anchor=(x,y,now)
            return Gesture.NONE
        if self._anchor is None:
            if centre: self._anchor=(x,y,now)
            return Gesture.NONE
        ax,ay,at=self._anchor
        if now-at > 2.0:  # stale anchor: re-anchor at centre
            self._anchor=(x,y,now) if centre else None
            return Gesture.NONE
        dx,dy=x-ax,y-ay
        need=max(self.s.swipe_distance,0.12)/max(self.s.sensitivity,0.01)
        if (now>=self._cooldown_until and abs(dx)>=need
                and abs(dx) > 1.5*abs(dy)):
            g=Gesture.SWIPE_RIGHT if dx>0 else Gesture.SWIPE_LEFT
            if not self.s.enabled_gestures.get(g.value,True): return Gesture.NONE
            self._armed=False; self._anchor=None
            self._cooldown_until=now+self.s.cooldown_seconds
            self._hist.clear(); self.last_gesture=g; return g
        return Gesture.NONE
