"""
Futuristic Cyberpunk HUD Toast Notification Widget.
"""
from typing import Optional
from PySide6.QtCore import Qt, QTimer, QPropertyAnimation, QEasingCurve, QPoint
from PySide6.QtWidgets import QWidget, QLabel, QHBoxLayout, QVBoxLayout, QGraphicsOpacityEffect, QFrame
from PySide6.QtGui import QColor, QFont


class CyberToast(QFrame):
    """Floating HUD notification toast."""

    def __init__(self, parent: QWidget, message: str, toast_type: str = "info", duration_ms: int = 4000):
        super().__init__(parent)
        self.duration_ms = duration_ms
        self._fade_connected = False  # tracks whether deleteLater is connected to anim.finished
        self.setWindowFlags(Qt.SubWindow | Qt.FramelessWindowHint)
        self.setAttribute(Qt.WA_TransparentForMouseEvents, False)

        colors = {
            "info": ("#00f3ff", "#0a1f28", "ℹ️"),
            "success": ("#00ff66", "#0a2617", "✓"),
            "warning": ("#ffaa00", "#261d0a", "⚠️"),
            "error": ("#ff0055", "#260a12", "✕")
        }

        accent_color, bg_tint, icon_symbol = colors.get(toast_type, colors["info"])

        self.setStyleSheet(f"""
            QFrame {{
                background-color: {bg_tint};
                border: 1px solid {accent_color};
                border-left: 4px solid {accent_color};
                border-radius: 6px;
            }}
        """)

        layout = QHBoxLayout(self)
        layout.setContentsMargins(14, 10, 14, 10)
        layout.setSpacing(10)

        # Icon Label
        lbl_icon = QLabel(icon_symbol)
        lbl_icon.setStyleSheet(f"color: {accent_color}; font-size: 16px; font-weight: bold; background: transparent;")
        layout.addWidget(lbl_icon)

        # Message Label
        lbl_msg = QLabel(message)
        lbl_msg.setWordWrap(True)
        lbl_msg.setStyleSheet(f"color: #e4ecff; font-size: 13px; font-weight: 500; background: transparent;")
        layout.addWidget(lbl_msg, 1)

        # Close hint
        lbl_close = QLabel("✕")
        lbl_close.setStyleSheet(f"color: {accent_color}; font-size: 12px; background: transparent;")
        lbl_close.setCursor(Qt.PointingHandCursor)
        layout.addWidget(lbl_close)

        # Opacity effect for fade animation
        self.opacity_effect = QGraphicsOpacityEffect(self)
        self.setGraphicsEffect(self.opacity_effect)
        self.opacity_effect.setOpacity(0.0)

        self.anim = QPropertyAnimation(self.opacity_effect, b"opacity")
        self.anim.setDuration(250)

        # Auto close timer
        self.timer = QTimer(self)
        self.timer.setSingleShot(True)
        self.timer.timeout.connect(self.fade_out)

    def show_toast(self) -> None:
        self.adjustSize()
        if self.parent():
            # Position at top right of parent
            p_geom = self.parent().geometry()
            x = p_geom.width() - self.width() - 25
            y = 55
            self.move(x, y)

        self.show()
        self.anim.stop()
        self.anim.setStartValue(0.0)
        self.anim.setEndValue(1.0)
        self.anim.setEasingCurve(QEasingCurve.OutCubic)
        self.anim.start()
        self.timer.start(self.duration_ms)

    def mousePressEvent(self, event) -> None:
        self.fade_out()

    def fade_out(self) -> None:
        self.timer.stop()
        self.anim.stop()
        # Guard: only connect deleteLater once — avoid both double-call and
        # the RuntimeWarning that PySide6 emits when disconnect() is called
        # on a signal that has no connections yet.
        if not self._fade_connected:
            self.anim.finished.connect(self.deleteLater)
            self._fade_connected = True
        self.anim.setStartValue(self.opacity_effect.opacity())
        self.anim.setEndValue(0.0)
        self.anim.setEasingCurve(QEasingCurve.InCubic)
        self.anim.start()


def show_toast(parent: QWidget, message: str, toast_type: str = "info", duration_ms: int = 4000) -> CyberToast:
    """Helper to display a CyberToast notification."""
    toast = CyberToast(parent, message, toast_type, duration_ms)
    toast.show_toast()
    return toast
