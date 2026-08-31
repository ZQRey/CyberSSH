"""
Server List Item Card with Responsive Layout and High-Contrast Accent Connect Button.
Adapted for flexible sidebar widths with dynamic theme colors.
"""
from typing import Dict, Any, Optional
from PySide6.QtCore import Qt, Signal
from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton, QFrame, QSizePolicy
)

from app.i18n import t


class ServerCard(QFrame):
    """Futuristic card widget displaying an SSH node with responsive action layout."""
    connect_clicked = Signal(str)
    edit_clicked = Signal(str)
    delete_clicked = Signal(str)
    ping_clicked = Signal(str)

    def __init__(self, server_data: Dict[str, Any], parent: Optional[QWidget] = None):
        super().__init__(parent)
        self.server_data = server_data
        self.server_id = server_data.get("id", "")
        self.is_online: Optional[bool] = None
        self.latency_ms: float = 0.0

        self.setObjectName("CardFrame")
        self.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Fixed)
        self.setCursor(Qt.PointingHandCursor)

        self._setup_ui()
        self.update_data(server_data)

    def _setup_ui(self) -> None:
        layout = QVBoxLayout(self)
        layout.setContentsMargins(12, 10, 12, 10)
        layout.setSpacing(6)

        # Row 1: Status Dot, Server Name, Group Badge
        row1 = QHBoxLayout()
        row1.setSpacing(8)

        self.lbl_status_dot = QLabel("●")
        self.lbl_status_dot.setStyleSheet("color: #4a5568; font-size: 14px;")
        row1.addWidget(self.lbl_status_dot)

        self.lbl_name = QLabel()
        self.lbl_name.setStyleSheet("color: #ffffff; font-weight: bold; font-size: 13px;")
        row1.addWidget(self.lbl_name, 1)

        self.lbl_proto = QLabel("SSH")
        self.lbl_proto.setStyleSheet("""
            background-color: #121522;
            color: #00f3ff;
            border: 1px solid #00f3ff;
            border-radius: 4px;
            padding: 1px 5px;
            font-size: 9px;
            font-weight: 800;
        """)
        row1.addWidget(self.lbl_proto)

        self.lbl_group = QLabel()
        self.lbl_group.setStyleSheet("""
            background-color: #161928;
            color: #b026ff;
            border: 1px solid #b026ff;
            border-radius: 4px;
            padding: 2px 6px;
            font-size: 10px;
            font-weight: 600;
        """)
        row1.addWidget(self.lbl_group)
        layout.addLayout(row1)

        # Row 2: Target user@host:port and Latency Pill
        row2 = QHBoxLayout()
        row2.setSpacing(8)

        self.lbl_endpoint = QLabel()
        self.lbl_endpoint.setStyleSheet("color: #00f3ff; font-family: 'Consolas', monospace; font-size: 12px;")
        row2.addWidget(self.lbl_endpoint, 1)

        self.lbl_latency = QLabel("-- ms")
        self.lbl_latency.setStyleSheet("color: #556075; font-size: 11px; font-family: 'Consolas', monospace;")
        row2.addWidget(self.lbl_latency)
        layout.addLayout(row2)

        # Row 3: Tags & Compact Action Buttons (PING, EDIT, DELETE)
        row3 = QHBoxLayout()
        row3.setSpacing(4)

        self.lbl_tags = QLabel()
        self.lbl_tags.setStyleSheet("color: #556075; font-size: 11px;")
        row3.addWidget(self.lbl_tags, 1)

        # Ping Button
        self.btn_ping = QPushButton(t("btn_ping"))
        self.btn_ping.setFixedSize(44, 22)
        self.btn_ping.setStyleSheet("""
            QPushButton {
                background: #161928;
                color: #8e9cb5;
                border: 1px solid #20283e;
                border-radius: 4px;
                font-size: 10px;
                font-weight: bold;
                padding: 0px;
            }
            QPushButton:hover {
                border: 1px solid #00f3ff;
                color: #00f3ff;
            }
        """)
        self.btn_ping.clicked.connect(lambda: self.ping_clicked.emit(self.server_id))
        row3.addWidget(self.btn_ping)

        # Edit Button
        self.btn_edit = QPushButton(t("btn_edit"))
        self.btn_edit.setFixedSize(44, 22)
        self.btn_edit.setStyleSheet("""
            QPushButton {
                background: #161928;
                color: #8e9cb5;
                border: 1px solid #20283e;
                border-radius: 4px;
                font-size: 10px;
                font-weight: bold;
                padding: 0px;
            }
            QPushButton:hover {
                border: 1px solid #b026ff;
                color: #b026ff;
            }
        """)
        self.btn_edit.clicked.connect(lambda: self.edit_clicked.emit(self.server_id))
        row3.addWidget(self.btn_edit)

        # Delete Button
        self.btn_del = QPushButton(t("btn_delete"))
        self.btn_del.setFixedSize(40, 22)
        self.btn_del.setStyleSheet("""
            QPushButton {
                background: #161928;
                color: #8e9cb5;
                border: 1px solid #20283e;
                border-radius: 4px;
                font-size: 10px;
                font-weight: bold;
                padding: 0px;
            }
            QPushButton:hover {
                border: 1px solid #ff0055;
                color: #ff0055;
            }
        """)
        self.btn_del.clicked.connect(lambda: self.delete_clicked.emit(self.server_id))
        row3.addWidget(self.btn_del)

        layout.addLayout(row3)

        # Row 4: High-Contrast 100% Full-Width Connect Button (Task 1)
        self.btn_connect = QPushButton(t("btn_connect"))
        self.btn_connect.setObjectName("ConnectButton")
        self.btn_connect.setFixedHeight(30)
        self.btn_connect.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Fixed)
        self.btn_connect.setCursor(Qt.PointingHandCursor)
        self.set_theme_accent("#00f3ff", "#0a0b10")
        self.btn_connect.clicked.connect(lambda: self.connect_clicked.emit(self.server_id))
        layout.addWidget(self.btn_connect)

    def set_theme_accent(self, accent_color: str, text_color: str) -> None:
        """Dynamically applies high-contrast theme styling to CONNECT button."""
        self.btn_connect.setStyleSheet(f"""
            QPushButton#ConnectButton {{
                background-color: {accent_color};
                color: {text_color};
                border: 1px solid {accent_color};
                border-radius: 6px;
                font-size: 12px;
                font-weight: 900;
                letter-spacing: 0.5px;
                padding: 4px;
            }}
            QPushButton#ConnectButton:hover {{
                background-color: #ffffff;
                color: #000000;
                border: 1px solid #ffffff;
            }}
            QPushButton#ConnectButton:pressed {{
                background-color: #161928;
                color: {accent_color};
                border: 1px solid {accent_color};
            }}
        """)

    def retranslate_ui(self) -> None:
        """Updates button localized strings."""
        self.btn_ping.setText(t("btn_ping"))
        self.btn_edit.setText(t("btn_edit"))
        self.btn_del.setText(t("btn_delete"))
        self.btn_connect.setText(t("btn_connect"))
        if self.is_online is False:
            self.lbl_latency.setText(t("status_offline"))

    def update_data(self, server_data: Dict[str, Any]) -> None:
        """Refreshes card labels."""
        self.server_data = server_data
        self.server_id = server_data.get("id", "")

        name = server_data.get("name", "Unnamed Server")
        user = server_data.get("user", "root")
        host = server_data.get("host", "127.0.0.1")
        port = server_data.get("port", 22)
        group = server_data.get("group", "Default")
        tags = server_data.get("tags", [])
        badge_color = server_data.get("color", "#00f3ff")

        protocol = server_data.get("protocol", "ssh").lower()
        if protocol == "rdp":
            self.lbl_proto.setText("🖥️ RDP")
            self.lbl_proto.setStyleSheet("""
                background-color: #1c1528;
                color: #ffaa00;
                border: 1px solid #ffaa00;
                border-radius: 4px;
                padding: 1px 5px;
                font-size: 9px;
                font-weight: 800;
            """)
        else:
            self.lbl_proto.setText("⚡ SSH")
            self.lbl_proto.setStyleSheet("""
                background-color: #121522;
                color: #00f3ff;
                border: 1px solid #00f3ff;
                border-radius: 4px;
                padding: 1px 5px;
                font-size: 9px;
                font-weight: 800;
            """)

        self.lbl_name.setText(name)
        self.lbl_endpoint.setText(f"{user}@{host}:{port}")
        self.lbl_group.setText(group)
        self.lbl_group.setStyleSheet(f"""
            background-color: #161928;
            color: {badge_color};
            border: 1px solid {badge_color};
            border-radius: 4px;
            padding: 2px 6px;
            font-size: 10px;
            font-weight: 600;
        """)

        if tags:
            self.lbl_tags.setText(" ".join([f"#{t}" for t in tags]))
        else:
            self.lbl_tags.setText("")

    def set_status(self, is_online: bool, latency_ms: float) -> None:
        """Updates online status dot and latency badge."""
        self.is_online = is_online
        self.latency_ms = latency_ms

        if is_online:
            self.lbl_status_dot.setText("●")
            self.lbl_status_dot.setStyleSheet("color: #00ff66; font-size: 14px;")
            self.lbl_latency.setText(f"{latency_ms:.0f} ms")
            self.lbl_latency.setStyleSheet("color: #00ff66; font-size: 11px; font-weight: bold; font-family: 'Consolas', monospace;")
        else:
            self.lbl_status_dot.setText("●")
            self.lbl_status_dot.setStyleSheet("color: #ff0055; font-size: 14px;")
            self.lbl_latency.setText(t("status_offline"))
            self.lbl_latency.setStyleSheet("color: #ff0055; font-size: 11px; font-weight: bold; font-family: 'Consolas', monospace;")

    def mouseDoubleClickEvent(self, event) -> None:
        self.connect_clicked.emit(self.server_id)
