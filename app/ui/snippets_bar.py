"""
Quick Command Snippets Bar for CyberSSH Terminal.
"""
from typing import List, Dict, Callable
from PySide6.QtCore import Qt, Signal
from PySide6.QtWidgets import QWidget, QHBoxLayout, QPushButton, QLabel, QScrollArea, QFrame

from app.i18n import t


class SnippetsBar(QWidget):
    """Horizontal bar containing quick action snippet buttons."""
    snippet_triggered = Signal(str)
    add_snippet_requested = Signal()
    manage_snippets_requested = Signal()

    def __init__(self, parent: QWidget = None):
        super().__init__(parent)
        self.setFixedHeight(38)
        self.setObjectName("SnippetsBar")

        main_layout = QHBoxLayout(self)
        main_layout.setContentsMargins(8, 2, 8, 2)
        main_layout.setSpacing(6)

        # Label
        self.lbl = QLabel(t("snippets_label"))
        self.lbl.setStyleSheet("color: #00f3ff; font-weight: bold; font-size: 11px; letter-spacing: 0.5px;")
        main_layout.addWidget(self.lbl)

        # Scroll area for snippet buttons
        self.scroll_area = QScrollArea(self)
        self.scroll_area.setWidgetResizable(True)
        self.scroll_area.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        self.scroll_area.setVerticalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        self.scroll_area.setFixedHeight(32)
        self.scroll_area.setStyleSheet("background: transparent !important; border: none;")
        self.scroll_area.viewport().setStyleSheet("background: transparent !important; border: none;")

        self.container = QWidget()
        self.container.setStyleSheet("background: transparent !important;")
        self.btn_layout = QHBoxLayout(self.container)
        self.btn_layout.setContentsMargins(0, 0, 0, 0)
        self.btn_layout.setSpacing(6)

        self.scroll_area.setWidget(self.container)
        main_layout.addWidget(self.scroll_area, 1)

        # Add custom snippet button
        self.btn_add = QPushButton(t("btn_add_snippet_bar"))
        self.btn_add.setToolTip(t("add_snippet_tooltip"))
        self.btn_add.setFixedHeight(26)
        self.btn_add.setStyleSheet("""
            QPushButton {
                background-color: #121726;
                color: #00f3ff;
                border: 1px dashed #00f3ff;
                border-radius: 4px;
                padding: 2px 10px;
                font-weight: bold;
                font-size: 11px;
            }
            QPushButton:hover {
                background-color: #00f3ff;
                color: #0a0b10;
            }
        """)
        self.btn_add.clicked.connect(self.add_snippet_requested.emit)
        main_layout.addWidget(self.btn_add)

        # Manage snippets modal button (gear / list)
        self.btn_manage = QPushButton(t("btn_manage_snippets_bar"))
        self.btn_manage.setToolTip(t("manage_snippets_tooltip"))
        self.btn_manage.setFixedHeight(26)
        self.btn_manage.setStyleSheet("""
            QPushButton {
                background-color: #161928;
                color: #8e9cb5;
                border: 1px solid #20283e;
                border-radius: 4px;
                padding: 2px 10px;
                font-weight: bold;
                font-size: 11px;
            }
            QPushButton:hover {
                border: 1px solid #00f3ff;
                color: #00f3ff;
            }
        """)
        self.btn_manage.clicked.connect(self.manage_snippets_requested.emit)
        main_layout.addWidget(self.btn_manage)

    def retranslate_ui(self) -> None:
        self.lbl.setText(t("snippets_label"))
        self.btn_add.setText(t("btn_add_snippet_bar"))
        self.btn_add.setToolTip(t("add_snippet_tooltip"))
        self.btn_manage.setText(t("btn_manage_snippets_bar"))
        self.btn_manage.setToolTip(t("manage_snippets_tooltip"))


    def set_snippets(self, snippets: List[Dict[str, str]]) -> None:
        """Populates snippet buttons from list."""
        while self.btn_layout.count():
            item = self.btn_layout.takeAt(0)
            widget = item.widget()
            if widget:
                widget.deleteLater()

        for snip in snippets:
            name = snip.get("name", "Cmd")
            cmd = snip.get("command", "")
            btn = QPushButton(name)
            btn.setToolTip(f"Send command: {cmd.strip()}")
            btn.setFixedHeight(24)
            btn.setStyleSheet("""
                QPushButton {
                    background-color: #121522;
                    color: #8e9cb5;
                    border: 1px solid #20283e;
                    border-radius: 4px;
                    padding: 2px 8px;
                    font-size: 11px;
                    font-weight: 600;
                }
                QPushButton:hover {
                    background-color: #1d253d;
                    color: #00ff66;
                    border: 1px solid #00ff66;
                }
                QPushButton:pressed {
                    background-color: #00ff66;
                    color: #0a0b10;
                }
            """)
            btn.clicked.connect(lambda checked, c=cmd: self.snippet_triggered.emit(c))
            self.btn_layout.addWidget(btn)

        self.btn_layout.addStretch()
