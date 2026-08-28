"""
Custom Futuristic Frameless Window Title Bar for CyberSSH.
Features:
- Precision Vector-Painted Window Control Buttons (Minimize, Maximize/Restore, Close)
- Seamless drag-to-move window dragging
- Double-click to Maximize / Restore
- Theme Switcher & Language Switcher dropdowns
- Status Chips & Ping Fleet button
"""
from typing import Optional
from PySide6.QtCore import Qt, QPoint, Signal, QRect
from PySide6.QtWidgets import (
    QWidget, QHBoxLayout, QLabel, QPushButton, QComboBox, QFrame
)
from PySide6.QtGui import QMouseEvent, QPainter, QColor, QPen, QBrush, QPaintEvent

from app.i18n import t, LANGUAGES
from app.ui.styles import THEMES


class WindowControlButton(QPushButton):
    """
    Vector-rendered precision window control button for Minimize, Maximize/Restore, and Close.
    Eliminates font encoding/DPI distortion with pixel-perfect vector painting.
    """

    def __init__(self, btn_type: str, parent: Optional[QWidget] = None):
        super().__init__(parent)
        self.btn_type = btn_type  # 'min', 'max', 'close'
        self.is_maximized = False
        self.setFixedSize(46, 36)
        self.setCursor(Qt.PointingHandCursor)
        self.setAttribute(Qt.WA_Hover, True)
        self.setFocusPolicy(Qt.NoFocus)

    def set_maximized(self, maximized: bool) -> None:
        if self.is_maximized != maximized:
            self.is_maximized = maximized
            self.update()

    def paintEvent(self, event: QPaintEvent) -> None:
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing, False)  # Crisp pixel edges for geometric icons

        w = self.width()
        h = self.height()
        cx = w / 2.0
        cy = h / 2.0

        is_hovered = self.underMouse()
        is_pressed = self.isDown()

        # 1. Background rendering
        if self.btn_type == "close":
            if is_pressed:
                painter.fillRect(self.rect(), QColor("#c4101f"))
            elif is_hovered:
                painter.fillRect(self.rect(), QColor("#e81123"))
            else:
                painter.fillRect(self.rect(), Qt.transparent)
        else:
            if is_pressed:
                painter.fillRect(self.rect(), QColor(255, 255, 255, 45))
            elif is_hovered:
                painter.fillRect(self.rect(), QColor(255, 255, 255, 25))
            else:
                painter.fillRect(self.rect(), Qt.transparent)

        # 2. Icon color
        if self.btn_type == "close" and is_hovered:
            icon_color = QColor("#ffffff")
        elif is_hovered:
            icon_color = QColor("#ffffff")
        else:
            icon_color = QColor("#8e9cb5")

        pen = QPen(icon_color)
        pen.setWidth(1)
        painter.setPen(pen)

        # 3. Vector Glyphs
        if self.btn_type == "min":
            # Clean horizontal bar
            painter.drawLine(int(cx - 5), int(cy + 1), int(cx + 5), int(cy + 1))

        elif self.btn_type == "max":
            if not self.is_maximized:
                # Single crisp square
                painter.drawRect(int(cx - 5), int(cy - 5), 10, 10)
            else:
                # Two overlapping squares (Restore)
                painter.drawRect(int(cx - 3), int(cy - 6), 8, 8)
                # Clear front area and draw front box
                painter.fillRect(int(cx - 6), int(cy - 3), 9, 9, QBrush(QColor("#0d0e16")))
                painter.drawRect(int(cx - 6), int(cy - 3), 8, 8)

        elif self.btn_type == "close":
            painter.setRenderHint(QPainter.Antialiasing, True)
            pen.setWidthF(1.2)
            painter.setPen(pen)
            # Diagonal X cross
            painter.drawLine(int(cx - 4.5), int(cy - 4.5), int(cx + 4.5), int(cy + 4.5))
            painter.drawLine(int(cx - 4.5), int(cy + 4.5), int(cx + 4.5), int(cy - 4.5))

        painter.end()


class CyberTitleBar(QFrame):
    """Custom top title bar for frameless Cyberpunk window."""
    minimize_clicked = Signal()
    maximize_clicked = Signal()
    close_clicked = Signal()
    theme_changed = Signal(str)
    language_changed = Signal(str)
    key_manager_clicked = Signal()
    ping_all_clicked = Signal()

    def __init__(self, parent: Optional[QWidget] = None):
        super().__init__(parent)
        self.setObjectName("CustomTitleBar")
        self.setFixedHeight(44)
        self._drag_pos = QPoint()

        self._setup_ui()

    def _setup_ui(self) -> None:
        layout = QHBoxLayout(self)
        layout.setContentsMargins(12, 0, 0, 0)
        layout.setSpacing(10)

        # 1. App Logo & Brand
        self.lbl_logo = QLabel("⚡ CYBER // SSH")
        self.lbl_logo.setStyleSheet("""
            color: #00f3ff;
            font-size: 14px;
            font-weight: 900;
            letter-spacing: 1.5px;
        """)
        layout.addWidget(self.lbl_logo)

        self.lbl_ver = QLabel("v1.0.0")
        self.lbl_ver.setStyleSheet("color: #8e9cb5; font-size: 10px; font-weight: bold;")
        layout.addWidget(self.lbl_ver)

        layout.addStretch()

        # 2. Theme Selector Dropdown
        self.lbl_theme = QLabel(t("theme_label"))
        self.lbl_theme.setStyleSheet("color: #8e9cb5; font-size: 11px; font-weight: bold;")
        layout.addWidget(self.lbl_theme)

        self.cmb_theme = QComboBox()
        self.cmb_theme.setFixedWidth(160)
        self.cmb_theme.setFixedHeight(26)
        for t_key, t_data in THEMES.items():
            self.cmb_theme.addItem(t_data["display_name"], t_key)
        self.cmb_theme.currentIndexChanged.connect(self._on_theme_changed)
        layout.addWidget(self.cmb_theme)

        # 3. Language Selector Dropdown
        self.lbl_lang = QLabel(t("lang_label"))
        self.lbl_lang.setStyleSheet("color: #8e9cb5; font-size: 11px; font-weight: bold;")
        layout.addWidget(self.lbl_lang)

        self.cmb_lang = QComboBox()
        self.cmb_lang.setFixedWidth(110)
        self.cmb_lang.setFixedHeight(26)
        for l_code, l_name in LANGUAGES.items():
            self.cmb_lang.addItem(l_name, l_code)
        self.cmb_lang.currentIndexChanged.connect(self._on_lang_changed)
        layout.addWidget(self.cmb_lang)

        # 4. SSH Key Quick Status Button
        self.btn_key = QPushButton(t("key_active"))
        self.btn_key.setFixedHeight(26)
        self.btn_key.setStyleSheet("""
            QPushButton {{
                background-color: #121624;
                color: #00ff66;
                border: 1px solid #00ff66;
                border-radius: 13px;
                padding: 2px 12px;
                font-size: 10px;
                font-weight: bold;
            }}
            QPushButton:hover {{
                background-color: #00ff66;
                color: #0a0b10;
            }}
        """)
        self.btn_key.clicked.connect(self.key_manager_clicked.emit)
        layout.addWidget(self.btn_key)

        # 5. Ping Fleet Button
        self.btn_ping_all = QPushButton(t("ping_all"))
        self.btn_ping_all.setFixedHeight(26)
        self.btn_ping_all.setStyleSheet("""
            QPushButton {{
                background-color: #121624;
                color: #b026ff;
                border: 1px solid #b026ff;
                border-radius: 13px;
                padding: 2px 12px;
                font-size: 10px;
                font-weight: bold;
            }}
            QPushButton:hover {{
                background-color: #b026ff;
                color: #ffffff;
            }}
        """)
        self.btn_ping_all.clicked.connect(self.ping_all_clicked.emit)
        layout.addWidget(self.btn_ping_all)

        # 6. Redesigned Vector Window Control Buttons (Task 2)
        win_controls_frame = QFrame()
        w_layout = QHBoxLayout(win_controls_frame)
        w_layout.setContentsMargins(4, 0, 0, 0)
        w_layout.setSpacing(0)

        self.btn_min = WindowControlButton("min", parent=self)
        self.btn_min.setToolTip("Minimize")
        self.btn_min.clicked.connect(self.minimize_clicked.emit)
        w_layout.addWidget(self.btn_min)

        self.btn_max = WindowControlButton("max", parent=self)
        self.btn_max.setToolTip("Maximize / Restore")
        self.btn_max.clicked.connect(self.maximize_clicked.emit)
        w_layout.addWidget(self.btn_max)

        self.btn_close = WindowControlButton("close", parent=self)
        self.btn_close.setToolTip("Close")
        self.btn_close.clicked.connect(self.close_clicked.emit)
        w_layout.addWidget(self.btn_close)

        layout.addWidget(win_controls_frame)

    def set_maximized_state(self, is_max: bool) -> None:
        """Updates maximize button vector to square or restore overlapping boxes."""
        self.btn_max.set_maximized(is_max)

    def retranslate_ui(self) -> None:
        """Updates text elements when language changes."""
        self.lbl_theme.setText(t("theme_label"))
        self.lbl_lang.setText(t("lang_label"))
        self.btn_key.setText(t("key_active"))
        self.btn_ping_all.setText(t("ping_all"))

    def set_theme_selection(self, theme_key: str) -> None:
        idx = self.cmb_theme.findData(theme_key)
        if idx >= 0:
            self.cmb_theme.blockSignals(True)
            self.cmb_theme.setCurrentIndex(idx)
            self.cmb_theme.blockSignals(False)

    def set_language_selection(self, lang_code: str) -> None:
        idx = self.cmb_lang.findData(lang_code)
        if idx >= 0:
            self.cmb_lang.blockSignals(True)
            self.cmb_lang.setCurrentIndex(idx)
            self.cmb_lang.blockSignals(False)

    def _on_theme_changed(self, index: int) -> None:
        key = self.cmb_theme.currentData()
        if key:
            self.theme_changed.emit(key)

    def _on_lang_changed(self, index: int) -> None:
        code = self.cmb_lang.currentData()
        if code:
            self.language_changed.emit(code)

    # ==================== Window Drag & Double-Click ====================

    def mousePressEvent(self, event: QMouseEvent) -> None:
        if event.button() == Qt.LeftButton:
            win = self.window()
            if win:
                self._drag_pos = event.globalPosition().toPoint() - win.frameGeometry().topLeft()
                event.accept()

    def mouseMoveEvent(self, event: QMouseEvent) -> None:
        if event.buttons() == Qt.LeftButton and not self._drag_pos.isNull():
            win = self.window()
            if win and not win.isMaximized():
                win.move(event.globalPosition().toPoint() - self._drag_pos)
                event.accept()

    def mouseReleaseEvent(self, event: QMouseEvent) -> None:
        self._drag_pos = QPoint()
        event.accept()

    def mouseDoubleClickEvent(self, event: QMouseEvent) -> None:
        if event.button() == Qt.LeftButton:
            self.maximize_clicked.emit()
            event.accept()
