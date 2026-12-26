"""PySide6 desktop UI: Dashboard / Calibration / Gestures / General + tray.

The window never activates itself when a gesture fires, so PowerPoint
keeps focus. Camera frames are processed in-memory and never saved.
"""
import sys, threading, time
from PySide6.QtCore import Qt, QTimer
from PySide6.QtGui import QAction, QIcon, QImage, QPainter, QPen, QPixmap
from PySide6.QtWidgets import (QApplication, QCheckBox, QComboBox, QDoubleSpinBox,
    QFormLayout, QLabel, QMainWindow, QPushButton, QSpinBox, QSystemTrayIcon,
    QTabWidget, QVBoxLayout, QWidget, QMenu, QMessageBox)
from ..core.camera_manager import CameraManager, CameraError
from ..core.config import Settings
from ..core.gesture_recognition import GestureEngine, FINGERS
from ..core.hand_tracking import MediaPipeHandTracker, MockHandTracker
from ..core.lifecycle import Lifecycle, State
from ..core.types import Gesture
from ..integrations.base import MockPresentationAdapter
from .notch import FloatingNotch

CONNECTIONS=[(0,1),(1,2),(2,3),(3,4),(0,5),(5,6),(6,7),(7,8),(5,9),(9,10),(10,11),
 (11,12),(9,13),(13,14),(14,15),(15,16),(13,17),(17,18),(18,19),(19,20),(0,17)]

def make_adapter():
    if sys.platform=="win32":
        from ..integrations.powerpoint_windows import WindowsPowerPointAdapter
        return WindowsPowerPointAdapter()
    if sys.platform=="darwin":
        from ..integrations.powerpoint_macos import MacOSPowerPointAdapter
        return MacOSPowerPointAdapter()
    return MockPresentationAdapter(active=False)  # dev/demo on other OSes

class MainWindow(QMainWindow):
    def __init__(self, settings=None, adapter=None, tracker=None, camera=None, demo=False):
        super().__init__()
        self.setWindowTitle("Gestly — Touchless Presentation Controller")
        import os
        _cands=[os.path.join(getattr(sys,"_MEIPASS",""),"assets","icon-256.png"),
                os.path.join(os.path.dirname(sys.executable),"_internal","assets","icon-256.png"),
                os.path.join(os.path.dirname(__file__),"..","..","assets","icon-256.png"),
                os.path.join(os.getcwd(),"assets","icon-256.png")]
        for _icon in _cands:
            if _icon and os.path.exists(_icon):
                self.setWindowIcon(QIcon(_icon)); break
        self.resize(820,560)
        self.settings=settings or Settings()
        self.adapter=adapter or make_adapter()
        self.lifecycle=Lifecycle(self.settings,self.adapter)
        self.engine=GestureEngine(self.settings)
        self.tracker=tracker or (MockHandTracker() if demo else MediaPipeHandTracker(num_hands=2))
        self.camera=camera or CameraManager(index=self.settings.camera_index)
        self._show_active=False; self._poll_busy=False
        self._camera_on=False; self._last_obs=None; self._cam_error=''; self._cam_retry_after=0
        tabs=QTabWidget(); self.setCentralWidget(tabs)
        tabs.addTab(self._dashboard(),"Dashboard")
        tabs.addTab(self._calibration(),"Calibration")
        tabs.addTab(self._gesture_settings(),"Gestures")
        tabs.addTab(self._general_settings(),"General")
        self.notch=FloatingNotch(); self.notch.hide()
        self._tray()
        self.poll_timer=QTimer(self); self.poll_timer.timeout.connect(self._poll); self.poll_timer.start(1000)
        self.frame_timer=QTimer(self); self.frame_timer.timeout.connect(self._frame)
        self._refresh()
    # ---------- tabs
    def _dashboard(self):
        w=QWidget(); lay=QVBoxLayout(w)
        self.status_label=QLabel(); self.camera_label=QLabel(); self.show_label=QLabel()
        self.gesture_label=QLabel("Last gesture: —"); self.action_label=QLabel("Last action: —")
        self.countdown_label=QLabel("")
        for x in (self.status_label,self.camera_label,self.show_label,
                  self.gesture_label,self.action_label,self.countdown_label): lay.addWidget(x)
        self.toggle_btn=QPushButton("Start / Stop gesture control")
        self.toggle_btn.clicked.connect(lambda: (self.lifecycle.toggle_manual(time.time()), self._sync_camera(), self._refresh()))
        lay.addWidget(self.toggle_btn)
        stop=QPushButton("Emergency stop (release camera now)")
        stop.clicked.connect(self._emergency); lay.addWidget(stop)
        re=QPushButton("Re-enable after emergency stop")
        re.clicked.connect(lambda: (self.lifecycle.reenable(), self._sync_camera(), self._refresh()))
        lay.addWidget(re); lay.addStretch(); return w
    def _calibration(self):
        w=QWidget(); lay=QVBoxLayout(w)
        lay.addWidget(QLabel("Show two fingers = next slide, one finger = previous slide (either hand). "
                             "Open palm held still = pause. Hold a fist = exit (with countdown)."))
        self.preview=QLabel("Camera preview appears here when gesture control is on.")
        self.preview.setMinimumSize(640,360); self.preview.setAlignment(Qt.AlignCenter)
        lay.addWidget(self.preview)
        self.hand_label=QLabel("Hand: not detected"); lay.addWidget(self.hand_label)
        lay.addStretch(); return w
    def _gesture_settings(self):
        w=QWidget(); form=QFormLayout(w); s=self.settings
        self.sens=QDoubleSpinBox(minimum=0.2,maximum=3.0,singleStep=0.1,value=s.sensitivity)
        self.cool=QDoubleSpinBox(minimum=0,maximum=5,singleStep=0.1,value=s.cooldown_seconds,suffix=" s")
        self.fist=QDoubleSpinBox(minimum=0.5,maximum=5,singleStep=0.1,value=s.fist_hold_seconds,suffix=" s")
        self.exit_cb=QCheckBox("Enable fist-hold exit gesture",checked=s.exit_gesture_enabled)
        for label,widget in [("Sensitivity",self.sens),("Cooldown",self.cool),
                             ("Fist hold to exit",self.fist)]: form.addRow(label,widget)
        form.addRow(self.exit_cb)
        for key,label in [("swipe_right","Swipe right"),("swipe_left","Swipe left"),
                          ("open_palm","Open palm (pause)")]:
            cb=QCheckBox(f"Enable {label}",checked=s.enabled_gestures.get(key,True))
            cb.toggled.connect(lambda v,k=key: s.enabled_gestures.__setitem__(k,v))
            form.addRow(cb)
        for widget,attr in [(self.sens,"sensitivity"),(self.cool,"cooldown_seconds"),
                            (self.fist,"fist_hold_seconds")]:
            widget.valueChanged.connect(lambda v,a=attr: setattr(s,a,v))
        self.exit_cb.toggled.connect(lambda v: setattr(s,"exit_gesture_enabled",v))
        return w
    def _general_settings(self):
        w=QWidget(); form=QFormLayout(w); s=self.settings
        self.mode=QComboBox(); self.mode.addItems(["both","automatic","manual"])
        self.mode.setCurrentText(s.activation_mode)
        self.mode.currentTextChanged.connect(lambda v: setattr(s,"activation_mode",v))
        self.cam=QSpinBox(minimum=0,maximum=10,value=s.camera_index)
        self.cam.valueChanged.connect(lambda v: setattr(s,"camera_index",v))
        form.addRow("Activation mode",self.mode); form.addRow("Camera index",self.cam)
        form.addRow(QLabel("Hotkey: Ctrl+Alt+Shift+G (Windows) · Control+Option+G (macOS)"))
        form.addRow(QLabel("Privacy: video is processed locally, never recorded or uploaded. "
                           "See docs/privacy.md."))
        form.addRow(QLabel("Gestly 0.1.0 — open source (MIT)"))
        return w
    def _tray(self):
        if not QSystemTrayIcon.isSystemTrayAvailable(): return
        self.tray=QSystemTrayIcon(self); self.tray.setToolTip("Gestly")
        import os
        _icon=os.path.join(os.path.dirname(__file__),"..","..","assets","icon-64.png")
        if os.path.exists(_icon): self.tray.setIcon(QIcon(_icon))
        menu=QMenu()
        for label,fn in [("Open Gestly",self.show),
                         ("Start / Stop",lambda:(self.lifecycle.toggle_manual(time.time()),self._sync_camera())),
                         ("Emergency stop",self._emergency),("Quit",QApplication.quit)]:
            a=QAction(label,self); a.triggered.connect(fn); menu.addAction(a)
        self.tray.setContextMenu(menu); self.tray.show()
    # ---------- runtime
    def _emergency(self):
        self.lifecycle.emergency_stop(); self._sync_camera(); self._refresh()
    def _poll(self):
        # PowerPoint COM/AppleScript can block for seconds; never call it
        # on the UI thread (that froze the window: "Not Responding").
        if not self._poll_busy:
            self._poll_busy=True
            def _check():
                try: self._show_active=bool(self.adapter.is_slideshow_active())
                except Exception: self._show_active=False
                self._poll_busy=False
            threading.Thread(target=_check,daemon=True).start()
        try: self.lifecycle.poll_slideshow(time.time(),active=self._show_active)
        except Exception: pass
        self._sync_camera(); self._refresh()
    def _sync_camera(self):
        want=self.lifecycle.camera_should_run
        if want and not self._camera_on and time.time()>=self._cam_retry_after:
            try:
                self.tracker.initialize(); self.camera.open()
                self._camera_on=True; self._cam_error=''; self.frame_timer.start(33)
            except Exception as e:
                # Keep the session state; show the reason on the Dashboard
                # and retry in 5s instead of emergency-stopping silently.
                self._cam_error=str(e); self._cam_retry_after=time.time()+5
                try: self.camera.release(); self.tracker.release()
                except Exception: pass
        elif not want and self._camera_on:
            self.frame_timer.stop(); self.camera.release(); self.tracker.release()
            self.engine.reset(); self._camera_on=False
    def _frame(self):
        frame=self.camera.read_rgb()
        if frame is None: return
        try:
            frame=frame[:, ::-1].copy()  # mirror: presenter's right = swipe right
        except Exception:
            pass
        now=time.time()
        try: observations=self.tracker.detect(frame,now)
        except Exception: observations=[]
        obs=None
        if observations:
            from ..core.gesture_recognition import classify_pose
            from ..core.types import Gesture as _G
            obs=next((o for o in observations
                      if classify_pose(o) in (_G.ONE_FINGER,_G.TWO_FINGERS,_G.CLOSED_FIST,_G.OPEN_PALM)),
                     observations[0])
        self._last_obs=obs
        gesture=self.engine.update(obs,now)
        if self.engine.fist_progress>0:
            self.countdown_label.setText(
                f"Exiting slideshow in {max(0,self.settings.fist_hold_seconds*(1-self.engine.fist_progress)):.1f}s — release fist to cancel")
        else: self.countdown_label.setText("")
        self.notch.set_hand_visible(obs is not None)
        self.notch.set_fist_progress(
            self.engine.fist_progress,
            max(0,self.settings.fist_hold_seconds*(1-self.engine.fist_progress)))
        if gesture is not Gesture.NONE:
            self.notch.flash_gesture(gesture.value)
            action=self.lifecycle.handle_gesture(gesture)
            self.gesture_label.setText(f"Last gesture: {gesture.value}")
            self.action_label.setText(f"Last action: {action.value}")
        self.hand_label.setText(
            f"Hand: {obs.handedness} ({obs.confidence:.0%}) · position x={obs.centroid.x:.2f} "
            f"(✌️ next · ☝️ previous)" if obs else "Hand: not detected")
        self._draw(frame,obs); self._refresh()
    def _draw(self,frame,obs):
        try:
            h,w=frame.shape[:2]
            img=QImage(frame.data,w,h,3*w,QImage.Format_RGB888).copy()
        except Exception:
            return
        if obs:
            p=QPainter(img); p.setPen(QPen(Qt.green,2))
            for a,b in CONNECTIONS:
                pa,pb=obs.landmarks[a],obs.landmarks[b]
                p.drawLine(int(pa.x*w),int(pa.y*h),int(pb.x*w),int(pb.y*h))
            p.end()
        self.preview.setPixmap(QPixmap.fromImage(img).scaled(
            self.preview.size(),Qt.KeepAspectRatio,Qt.SmoothTransformation))
    def _refresh(self):
        self.status_label.setText(f"Status: {self.lifecycle.state.name} · activation: {self.settings.activation_mode}")
        self.camera_label.setText(f"Camera: {'on' if self._camera_on else 'off'}"
            + (f" — {self._cam_error}" if self._cam_error and not self._camera_on else ""))
        active=self._show_active
        self.show_label.setText(f"PowerPoint slideshow: {'active' if active else 'not active'}")
        state=self.lifecycle.state.name
        notch_state={"ACTIVE":"active","PAUSED":"paused","MANUAL_TEST":"manual",
                     "EMERGENCY_STOPPED":"stopped"}.get(state)
        if notch_state and self.settings.show_notch:
            self.notch.set_state(notch_state); self.notch.show()
        else:
            self.notch.hide()
    def closeEvent(self,event):
        self.frame_timer.stop(); self.poll_timer.stop(); self.notch.hide()
        self.camera.release(); self.tracker.release(); super().closeEvent(event)
