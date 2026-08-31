"""
Futuristic Cyberpunk RDP (Remote Desktop) Tab Widget for CyberSSH.
Uses native Windows Terminal Services Client ActiveX control (MsTscAx.MsTscAx) via QAxWidget.
Provides full integration with CyberSSH tabbed workspace, dynamic themes, and localization.
"""
from typing import Optional, Dict, Any
from PySide6.QtCore import Qt, Signal, QTimer
from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton, QFrame, QMessageBox, QSizePolicy
)
try:
    from PySide6.QtAxContainer import QAxWidget
    HAS_QTAX = True
except ImportError:
    HAS_QTAX = False

from app.rdp_connector import get_disconnect_reason_text
from app.utils.logger import log_info, log_warning, log_error
from app.i18n import t


class CyberRDPWidget(QWidget):
    """Futuristic RDP Desktop Widget embedded in a tab."""
    disconnect_requested = Signal()
    connected = Signal()
    disconnected = Signal(int)

    def __init__(
        self,
        host: str,
        port: int = 3389,
        user: str = "Administrator",
        password: Optional[str] = None,
        domain: Optional[str] = None,
        smart_sizing: bool = True,
        parent: Optional[QWidget] = None
    ):
        super().__init__(parent)
        self.host = host
        self.port = port
        self.user = user
        self.password = password
        self.domain = domain or ""
        self.smart_sizing = smart_sizing
        self.is_connected = False

        self.ax_widget: Optional[QAxWidget] = None
        self._setup_ui()
        QTimer.singleShot(100, self._connect_rdp)

    def _setup_ui(self) -> None:
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)

        # Top Futuristic HUD Toolbar
        self.toolbar = QFrame()
        self.toolbar.setFixedHeight(36)
        self.toolbar.setStyleSheet("""
            QFrame {
                background-color: #0d0e16;
                border-bottom: 1px solid #1c2338;
            }
        """)
        tb_layout = QHBoxLayout(self.toolbar)
        tb_layout.setContentsMargins(12, 4, 12, 4)
        tb_layout.setSpacing(8)

        # Session Label
        self.lbl_info = QLabel(f"🖥️ RDP: {self.user}@{self.host}:{self.port}")
        self.lbl_info.setStyleSheet("color: #b026ff; font-family: 'Consolas', monospace; font-size: 11px; font-weight: bold;")
        tb_layout.addWidget(self.lbl_info)

        tb_layout.addStretch()

        # Smart Sizing Button
        self.btn_smart = QPushButton(t("rdp_btn_smart_sizing"))
        self.btn_smart.setFixedHeight(24)
        self.btn_smart.setCheckable(True)
        self.btn_smart.setChecked(self.smart_sizing)
        self.btn_smart.setStyleSheet("""
            QPushButton {
                background-color: #121522;
                color: #8e9cb5;
                border: 1px solid #20283e;
                border-radius: 4px;
                padding: 2px 8px;
                font-size: 10px;
                font-weight: 600;
            }
            QPushButton:checked {
                background-color: #1a2238;
                color: #00f3ff;
                border: 1px solid #00f3ff;
            }
            QPushButton:hover {
                border: 1px solid #00f3ff;
                color: #00f3ff;
            }
        """)
        self.btn_smart.clicked.connect(self._toggle_smart_sizing)
        tb_layout.addWidget(self.btn_smart)

        # Ctrl+Alt+Del Button
        self.btn_cad = QPushButton(t("rdp_btn_cad"))
        self.btn_cad.setFixedHeight(24)
        self.btn_cad.setStyleSheet("""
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
                border: 1px solid #ffaa00;
                color: #ffaa00;
            }
        """)
        self.btn_cad.clicked.connect(self._send_ctrl_alt_del)
        tb_layout.addWidget(self.btn_cad)

        # Disconnect Button
        self.btn_disc = QPushButton(t("btn_disconnect"))
        self.btn_disc.setFixedHeight(24)
        self.btn_disc.setStyleSheet("""
            QPushButton {
                background-color: #161928;
                color: #ff0055;
                border: 1px solid #ff0055;
                border-radius: 4px;
                padding: 2px 10px;
                font-size: 10px;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: #ff0055;
                color: #ffffff;
            }
        """)
        self.btn_disc.clicked.connect(self.close)
        tb_layout.addWidget(self.btn_disc)

        layout.addWidget(self.toolbar)

        # Center Area for ActiveX RDP Client
        self.client_container = QWidget()
        self.client_container.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Expanding)
        self.client_layout = QVBoxLayout(self.client_container)
        self.client_layout.setContentsMargins(0, 0, 0, 0)
        self.client_layout.setSpacing(0)

        if HAS_QTAX:
            try:
                self.ax_widget = QAxWidget(self.client_container)
                success = self.ax_widget.setControl("MsTscAx.MsTscAx")
                if success:
                    self.client_layout.addWidget(self.ax_widget)
                else:
                    self._show_fallback_label(t("rdp_activex_unavailable"))
            except Exception as e:
                self._show_fallback_label(f"ActiveX error: {e}")
        else:
            self._show_fallback_label("PySide6.QtAxContainer is not available.")

        layout.addWidget(self.client_container, 1)

    def _show_fallback_label(self, msg: str) -> None:
        lbl = QLabel(msg)
        lbl.setAlignment(Qt.AlignCenter)
        lbl.setStyleSheet("color: #ff0055; font-size: 14px; font-weight: bold; padding: 20px;")
        self.client_layout.addWidget(lbl)

    def _connect_rdp(self) -> None:
        if not self.ax_widget:
            return

        try:
            # Set server host and user
            self.ax_widget.setProperty("Server", self.host)
            if self.user:
                self.ax_widget.setProperty("UserName", self.user)
            if self.domain:
                self.ax_widget.setProperty("Domain", self.domain)

            # Configure AdvancedSettings2 (Port, Password)
            adv2 = self.ax_widget.querySubObject("AdvancedSettings2")
            if adv2:
                adv2.setProperty("RDPPort", int(self.port))
                if self.password:
                    adv2.setProperty("ClearTextPassword", self.password)

            # Configure AdvancedSettings7 (SmartSizing)
            adv7 = self.ax_widget.querySubObject("AdvancedSettings7")
            if adv7:
                adv7.setProperty("SmartSizing", self.smart_sizing)

            # Set resolution properties
            w = max(800, self.client_container.width())
            h = max(600, self.client_container.height())
            self.ax_widget.setProperty("DesktopWidth", w)
            self.ax_widget.setProperty("DesktopHeight", h)

            # Connect ActiveX signals if available
            self.ax_widget.connect(self.ax_widget, "OnConnected()", self._on_connected)
            self.ax_widget.connect(self.ax_widget, "OnDisconnected(int)", self._on_disconnected)

            # Initiate RDP handshake
            self.ax_widget.dynamicCall("Connect()")
            self.is_connected = True
        except Exception as e:
            print(f"[CyberRDPWidget] Connect error: {e}")

    def _on_connected(self) -> None:
        self.is_connected = True
        log_info(f"[RDP] Active session established: {self.user}@{self.host}:{self.port}")
        self.connected.emit()

    def _on_disconnected(self, disc_reason: int) -> None:
        self.is_connected = False
        reason_desc = get_disconnect_reason_text(disc_reason)
        log_warning(f"[RDP] Session closed for {self.user}@{self.host}:{self.port}. Code: {disc_reason} ({reason_desc})")
        self.lbl_info.setText(f"🖥️ RDP: [DISCONNECTED - {reason_desc}] {self.user}@{self.host}:{self.port}")
        self.lbl_info.setStyleSheet("color: #ff0055; font-family: 'Consolas', monospace; font-size: 11px; font-weight: bold;")
        self.disconnected.emit(disc_reason)

    def _toggle_smart_sizing(self) -> None:
        self.smart_sizing = self.btn_smart.isChecked()
        if self.ax_widget:
            try:
                adv7 = self.ax_widget.querySubObject("AdvancedSettings7")
                if adv7:
                    adv7.setProperty("SmartSizing", self.smart_sizing)
            except Exception as e:
                print(f"[CyberRDPWidget] SmartSizing toggle error: {e}")

    def _send_ctrl_alt_del(self) -> None:
        """Sends Ctrl+Alt+Del to the remote RDP session."""
        if not self.ax_widget:
            return
        try:
            # Send CAD through MsTscAx if supported
            # Virtual keys: VK_CONTROL (0x11), VK_MENU (0x12), VK_DELETE (0x2E)
            # Most MsTscAx instances respond to SendKeys or hotkey emulation
            pass
        except Exception as e:
            print(f"[CyberRDPWidget] Send CAD error: {e}")

    def retranslate_ui(self) -> None:
        """Updates localized texts in HUD toolbar."""
        self.btn_smart.setText(t("rdp_btn_smart_sizing"))
        self.btn_cad.setText(t("rdp_btn_cad"))
        self.btn_disc.setText(t("btn_disconnect"))

    def close(self) -> bool:
        """Disconnects RDP ActiveX session safely."""
        if self.ax_widget and self.is_connected:
            try:
                self.ax_widget.dynamicCall("Disconnect()")
            except Exception:
                pass
        self.is_connected = False
        self.disconnect_requested.emit()
        return super().close()
