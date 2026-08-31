"""
Real-time Cyberpunk Log Stream Widget for CyberSSH Dashboard.
Displays live log records streamed directly from the logger subsystem with syntax coloring.
"""
import os
import subprocess
from typing import Optional

from PySide6.QtCore import Qt, Slot
from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton,
    QCheckBox, QPlainTextEdit, QFrame, QMessageBox
)
from PySide6.QtGui import QTextCursor, QColor, QTextCharFormat, QFont

from app.utils.logger import log_emitter, get_log_contents, clear_log_file, get_log_file_path
from app.i18n import t


class CyberLogWidget(QFrame):
    """Futuristic real-time embedded log streaming HUD widget."""

    def __init__(self, parent: Optional[QWidget] = None):
        super().__init__(parent)
        self.setObjectName("CyberLogWidget")
        self.setFixedHeight(220)
        self.setStyleSheet("""
            QFrame#CyberLogWidget {
                background-color: #0d0e16;
                border: 1px solid #1c2338;
                border-radius: 8px;
            }
        """)

        self._setup_ui()
        self._load_initial_logs()

        # Connect live log stream signal from logger subsystem
        log_emitter.log_record.connect(self.append_log_entry)

    def _setup_ui(self) -> None:
        layout = QVBoxLayout(self)
        layout.setContentsMargins(12, 8, 12, 10)
        layout.setSpacing(6)

        # Header Bar
        hdr_layout = QHBoxLayout()
        hdr_layout.setSpacing(8)

        self.lbl_title = QLabel(t("log_widget_title"))
        self.lbl_title.setStyleSheet("color: #e4ecff; font-size: 11px; font-weight: bold; letter-spacing: 1px;")
        hdr_layout.addWidget(self.lbl_title)

        self.lbl_live = QLabel(t("log_widget_live"))
        self.lbl_live.setStyleSheet("color: #00ff66; font-size: 10px; font-weight: 900; background: #0a2016; padding: 1px 6px; border-radius: 3px; border: 1px solid #00ff66;")
        hdr_layout.addWidget(self.lbl_live)

        hdr_layout.addStretch()

        # Auto-scroll toggle
        self.chk_autoscroll = QCheckBox(t("log_widget_autoscroll"))
        self.chk_autoscroll.setChecked(True)
        self.chk_autoscroll.setStyleSheet("""
            QCheckBox {
                color: #8e9cb5;
                font-size: 11px;
            }
            QCheckBox::indicator {
                width: 12px;
                height: 12px;
                border: 1px solid #20283e;
                background: #121522;
                border-radius: 2px;
            }
            QCheckBox::indicator:checked {
                background: #00f3ff;
                border: 1px solid #00f3ff;
            }
        """)
        hdr_layout.addWidget(self.chk_autoscroll)

        # Clear log button
        self.btn_clear = QPushButton(t("btn_clear_log_widget"))
        self.btn_clear.setToolTip(t("log_widget_clear_tooltip"))
        self.btn_clear.setFixedHeight(24)
        self.btn_clear.setStyleSheet("""
            QPushButton {
                background-color: #121522;
                color: #8e9cb5;
                border: 1px solid #20283e;
                border-radius: 4px;
                padding: 2px 8px;
                font-size: 10px;
                font-weight: 600;
            }
            QPushButton:hover {
                background-color: #ff0055;
                color: #ffffff;
                border: 1px solid #ff0055;
            }
        """)
        self.btn_clear.clicked.connect(self._clear_logs)
        hdr_layout.addWidget(self.btn_clear)

        # Open log directory button
        self.btn_folder = QPushButton(t("btn_log_folder_widget"))
        self.btn_folder.setToolTip(t("log_widget_folder_tooltip"))
        self.btn_folder.setFixedHeight(24)
        self.btn_folder.setStyleSheet("""
            QPushButton {
                background-color: #121522;
                color: #8e9cb5;
                border: 1px solid #20283e;
                border-radius: 4px;
                padding: 2px 8px;
                font-size: 10px;
                font-weight: 600;
            }
            QPushButton:hover {
                background-color: #1a2238;
                color: #00f3ff;
                border: 1px solid #00f3ff;
            }
        """)
        self.btn_folder.clicked.connect(self._open_log_folder)
        hdr_layout.addWidget(self.btn_folder)

        layout.addLayout(hdr_layout)


        # Terminal text area
        self.txt_log = QPlainTextEdit()
        self.txt_log.setReadOnly(True)
        self.txt_log.setStyleSheet("""
            QPlainTextEdit {
                background-color: #08090f;
                color: #8e9cb5;
                border: 1px solid #161a29;
                border-radius: 4px;
                font-family: 'Consolas', 'Courier New', monospace;
                font-size: 11px;
                line-height: 1.3;
                padding: 6px;
            }
        """)
        layout.addWidget(self.txt_log, 1)

    def _load_initial_logs(self) -> None:
        """Loads the most recent log file entries."""
        content = get_log_contents()
        if content and content != "Log file is empty.":
            # Add lines with formatting
            for line in content.splitlines()[-100:]:  # Last 100 entries
                if line.strip():
                    level = "INFO"
                    if "[ERROR]" in line:
                        level = "ERROR"
                    elif "[WARNING]" in line:
                        level = "WARNING"
                    elif "[DEBUG]" in line:
                        level = "DEBUG"
                    self._append_formatted_line(level, line)
        self._scroll_to_bottom()

    @Slot(str, str)
    def append_log_entry(self, level: str, text: str) -> None:
        """Appends a new streamed log entry with appropriate color."""
        self._append_formatted_line(level, text)
        if self.chk_autoscroll.isChecked():
            self._scroll_to_bottom()

    def _append_formatted_line(self, level: str, text: str) -> None:
        cursor = self.txt_log.textCursor()
        cursor.movePosition(QTextCursor.End)

        fmt = QTextCharFormat()
        level_upper = level.upper()
        if "ERROR" in level_upper:
            fmt.setForeground(QColor("#ff0055"))
        elif "WARNING" in level_upper:
            fmt.setForeground(QColor("#ffaa00"))
        elif "DEBUG" in level_upper:
            fmt.setForeground(QColor("#556075"))
        elif "RDP" in text or "SSH" in text:
            fmt.setForeground(QColor("#00f3ff"))
        else:
            fmt.setForeground(QColor("#00ff66"))

        cursor.insertText(text + "\n", fmt)

    def _scroll_to_bottom(self) -> None:
        cursor = self.txt_log.textCursor()
        cursor.movePosition(QTextCursor.End)
        self.txt_log.setTextCursor(cursor)

    def _clear_logs(self) -> None:
        reply = QMessageBox.question(
            self,
            "Clear Logs",
            "Are you sure you want to clear the system event stream?",
            QMessageBox.Yes | QMessageBox.No
        )
        if reply == QMessageBox.Yes:
            clear_log_file()
            self.txt_log.clear()

    def _open_log_folder(self) -> None:
        log_path = get_log_file_path()
        folder = os.path.dirname(log_path)
        try:
            if os.name == "nt":
                os.startfile(folder)
            else:
                subprocess.Popen(["xdg-open", folder])
        except Exception as e:
            QMessageBox.warning(self, "Error", f"Could not open folder: {e}")

    def retranslate_ui(self) -> None:
        """Updates localized texts in log widget header."""
        self.lbl_title.setText(t("log_widget_title"))
        self.lbl_live.setText(t("log_widget_live"))
        self.chk_autoscroll.setText(t("log_widget_autoscroll"))
        self.btn_clear.setText(t("btn_clear_log_widget"))
        self.btn_clear.setToolTip(t("log_widget_clear_tooltip"))
        self.btn_folder.setText(t("btn_log_folder_widget"))
        self.btn_folder.setToolTip(t("log_widget_folder_tooltip"))

