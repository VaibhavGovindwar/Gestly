"""Black pill notch overlay, stuck to the top edge where the camera is.

Transparent black-glass rounded pill (per Vaibhav's reference screenshot): status
text on the left, coloured dot on the right. Shows only Gestly's own status
("Gestly is active", gesture flashes, fist-exit countdown) — never the
presentation name, slide title, or any slide content. Frameless,
always-on-top, never takes keyboard focus. Drag sideways along the top
edge; double-click recentres it under the camera.
"""
from PySide6.QtCore import Qt, QTimer
from PySide6.QtGui import QColor, QLinearGradient, QPainter, QPainterPath, QPen
from PySide6.QtWidgets import QApplication, QHBoxLayout, QLabel, QProgressBar, QVBoxLayout, QWidget

STYLES = {
    "active": ("#22c55e", "Gestly is active"),
    "paused": ("#f59e0b", "Gestly paused"),
    "manual": ("#38bdf8", "Gestly test mode"),
    "stopped": ("#ef4444", "Gestly stopped"),
}
GESTURE_TEXT = {
    "swipe_right": "✌️  Next slide",
    "swipe_left": "☝️  Previous slide",
    "open_palm": "✋  Pause / resume",
    "closed_fist": "✊  Exiting slideshow",
}
RADIUS = 26      # rounded bottom corners
FILLET = 14      # concave blend into the top screen edge


class FloatingNotch(QWidget):
    """Liquid-glass status notch, flush with the top (camera) edge."""

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowFlags(Qt.FramelessWindowHint | Qt.WindowStaysOnTopHint
                            | Qt.Tool | Qt.WindowDoesNotAcceptFocus)
        self.setAttribute(Qt.WA_TranslucentBackground)
        self.setAttribute(Qt.WA_ShowWithoutActivating)
        self.setAttribute(Qt.WA_TransparentForMouseEvents)  # clicks pass to PowerPoint
        self._drag_x = None
        self._state = "active"
        self.setMinimumWidth(260)

        outer = QVBoxLayout(self)
        outer.setContentsMargins(20, 11, 18, 11)
        outer.setSpacing(6)
        row = QHBoxLayout(); row.setSpacing(9)
        self.dot = QLabel("●"); self.dot.setStyleSheet("color:#22c55e;font-size:13px;background:transparent;")
        self.label = QLabel("Gestly is active")
        self.label.setStyleSheet(
            "color:#ffffff;font-size:14px;font-weight:600;background:transparent;")
        self.hand = QLabel("✋")
        self.hand.setStyleSheet("color:rgba(255,255,255,120);font-size:13px;background:transparent;")
        row.addWidget(self.label); row.addStretch(1)
        row.addWidget(self.hand); row.addWidget(self.dot)
        outer.addLayout(row)
        self.bar = QProgressBar(self); self.bar.setRange(0, 100); self.bar.setValue(0)
        self.bar.setTextVisible(False); self.bar.setFixedHeight(4); self.bar.hide()
        self.bar.setStyleSheet(
            "QProgressBar{background:rgba(255,255,255,50);border:none;border-radius:2px;}"
            "QProgressBar::chunk{background:#ef4444;border-radius:2px;}")
        outer.addWidget(self.bar)
        self.adjustSize(); self._stick_to_top()
        self._flash_timer = QTimer(self); self._flash_timer.setSingleShot(True)
        self._flash_timer.timeout.connect(lambda: self.set_state(self._state))
        self._dim_timer = QTimer(self); self._dim_timer.setSingleShot(True)
        self._dim_timer.timeout.connect(lambda: self.setWindowOpacity(0.35))
        self._wake()

    # -- liquid glass body -------------------------------------------------
    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing)
        rect = self.rect().adjusted(1, 1, -1, -1)
        radius = rect.height() / 2
        path = QPainterPath()
        path.addRoundedRect(rect.x(), rect.y(), rect.width(), rect.height(),
                            radius, radius)
        grad = QLinearGradient(0, 0, 0, self.height())
        grad.setColorAt(0.0, QColor(20, 24, 38, 118))   # liquid transparent
        grad.setColorAt(0.5, QColor(5, 5, 8, 96))
        grad.setColorAt(1.0, QColor(5, 5, 8, 132))
        painter.fillPath(path, grad)                     # slide shows through
        painter.setPen(QPen(QColor(255, 255, 255, 90), 1))
        painter.drawPath(path)
        hi = QLinearGradient(0, 0, 0, self.height() * 0.55)
        hi.setColorAt(0.0, QColor(255, 255, 255, 42))
        hi.setColorAt(1.0, QColor(255, 255, 255, 0))
        painter.save(); painter.setClipPath(path)
        painter.fillRect(0, 0, self.width(), int(self.height() * 0.55), hi)
        painter.restore()

    # -- placement: stuck to the top edge, centred under the camera --------
    def _stick_to_top(self, centre_x=None):
        screen = QApplication.primaryScreen()
        if not screen:
            return
        geo = screen.geometry()          # full screen, incl. under the camera
        cx = centre_x if centre_x is not None else geo.center().x()
        x = max(geo.left(), min(cx - self.width() // 2, geo.right() - self.width() + 1))
        self.move(x, geo.top() + 8)      # stuck to top, centred under camera

    def resizeEvent(self, event):
        super().resizeEvent(event)
        if self.isVisible():             # stay glued to the top on resize
            self._stick_to_top(self.frameGeometry().center().x())

    # -- status API (unchanged for MainWindow) -----------------------------
    def _wake(self):
        self.setWindowOpacity(1.0)
        self._dim_timer.start(4000)   # dim over the slide after 4s idle

    def set_state(self, state: str):
        self._wake()
        self._state = state
        colour, text = STYLES.get(state, STYLES["active"])
        self.dot.setStyleSheet(f"color:{colour};font-size:13px;background:transparent;")
        self.label.setText(text); self.adjustSize()

    def set_hand_visible(self, visible: bool):
        self.hand.setStyleSheet(
            "color:#ffffff;font-size:13px;background:transparent;" if visible
            else "color:rgba(255,255,255,70);font-size:13px;background:transparent;")

    def flash_gesture(self, gesture_value: str):
        self._wake()
        text = GESTURE_TEXT.get(gesture_value)
        if text:
            self.label.setText(text); self.adjustSize()
            self._flash_timer.start(1400)

    def set_fist_progress(self, progress: float, seconds_left: float = 0.0):
        if progress > 0:
            self._wake()
            self.bar.show(); self.bar.setValue(int(progress * 100))
            self.label.setText(f"✊  Exiting in {seconds_left:.1f}s — release to cancel")
            self.adjustSize()
        else:
            self.bar.hide()
            if not self._flash_timer.isActive():
                self.set_state(self._state)

    # Drag sideways along the top edge only; double-click recentres.
    def mousePressEvent(self, event):
        if event.button() == Qt.LeftButton:
            self._drag_x = event.globalPosition().toPoint().x() - self.frameGeometry().left()
    def mouseMoveEvent(self, event):
        if self._drag_x is not None:
            self._stick_to_top(event.globalPosition().toPoint().x() - self._drag_x
                               + self.width() // 2)
    def mouseReleaseEvent(self, event):
        self._drag_x = None
    def mouseDoubleClickEvent(self, event):
        self._stick_to_top()
