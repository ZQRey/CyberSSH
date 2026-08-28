#!/usr/bin/env python3
"""
CyberSSH - Main Entry Point.
Launches the Cyberpunk Windows Desktop SSH Connection Manager & Terminal.
"""
import os
import sys

# Ensure project root is in sys.path
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
if BASE_DIR not in sys.path:
    sys.path.insert(0, BASE_DIR)

from PySide6.QtCore import Qt
from PySide6.QtWidgets import QApplication
from PySide6.QtGui import QIcon, QPixmap, QPainter, QColor, QFont, QPen

from app.ui.main_window import CyberMainWindow


def create_app_icon() -> QIcon:
    """Generates a dynamic neon cyberpunk application icon."""
    pixmap = QPixmap(128, 128)
    pixmap.fill(Qt.transparent)

    painter = QPainter(pixmap)
    painter.setRenderHint(QPainter.Antialiasing)

    # Dark rounded background
    painter.setBrush(QColor("#0a0b10"))
    painter.setPen(QPen(QColor("#00f3ff"), 4))
    painter.drawRoundedRect(6, 6, 116, 116, 24, 24)

    # Inner glow
    painter.setPen(QPen(QColor("#b026ff"), 2))
    painter.drawRoundedRect(14, 14, 100, 100, 18, 18)

    # Terminal prompt symbol >_
    painter.setPen(QColor("#00f3ff"))
    font = QFont("Consolas", 36, QFont.Bold)
    painter.setFont(font)
    painter.drawText(pixmap.rect(), Qt.AlignCenter, ">_")

    painter.end()
    return QIcon(pixmap)


def main():
    # Enable High-DPI scaling
    QApplication.setHighDpiScaleFactorRoundingPolicy(
        Qt.HighDpiScaleFactorRoundingPolicy.PassThrough
    )

    app = QApplication(sys.argv)
    app.setApplicationName("CyberSSH")
    app.setApplicationVersion("1.0.0")
    app.setOrganizationName("CyberSSH")

    # Set icon
    icon = create_app_icon()
    app.setWindowIcon(icon)

    window = CyberMainWindow()
    window.setWindowIcon(icon)
    window.show()

    sys.exit(app.exec())


if __name__ == "__main__":
    main()
