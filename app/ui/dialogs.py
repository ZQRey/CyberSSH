"""
Cyberpunk Dialog Modals for CyberSSH:
- AddEditServerDialog: Fixed method signatures, high-contrast labels, dynamic errors, localized placeholders
- PasswordPromptDialog: Automated SSH Key Deployment password request
- KeyPassphraseDialog: Prompt for unlocking encrypted private key
- KeyManagerDialog: Local SSH Key viewer, Passphrase protection generator, OpenSSH export
- AddSnippetDialog: Custom command snippet creator
"""
import os
import sys
import traceback
import subprocess
from typing import Dict, Any, Optional
from PySide6.QtCore import Qt, Signal
from PySide6.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout, QLabel, QLineEdit,
    QPushButton, QComboBox, QTextEdit, QSpinBox, QFrame,
    QColorDialog, QMessageBox, QApplication, QListWidget,
    QListWidgetItem, QPlainTextEdit, QSplitter
)
from PySide6.QtGui import QColor, QFont

from app.ssh_key_manager import SSHKeyManager
from app.utils.helpers import check_tcp_port, get_ssh_dir
from app.utils.logger import get_log_contents, clear_log_file, get_log_file_path, log_info
from app.i18n import t


class AddEditServerDialog(QDialog):
    """Modal for creating or editing SSH server details with high-contrast labels and dynamic i18n."""

    def __init__(self, server_data: Optional[Dict[str, Any]] = None, groups: Optional[list] = None, parent=None):
        super().__init__(parent)
        self.server_data = server_data or {}
        self.is_edit = bool(server_data and "id" in server_data)
        self.groups = groups or ["Default", "Core Infrastructure", "Local Development", "Cloud Cluster"]
        self.result_data: Dict[str, Any] = {}

        # Fix #18: compute title once here, reuse in _setup_ui via instance attribute
        self._title_text = t("dlg_edit_node_title") if self.is_edit else t("dlg_add_node_title")
        self.setWindowTitle(self._title_text)
        self.setFixedWidth(480)
        self.setStyleSheet("""
            QDialog {
                background-color: #0a0b10;
                border: 1px solid #00f3ff;
            }
            QLabel {
                color: #8e9cb5;
                font-weight: 600;
                font-size: 12px;
            }
        """)

        self._setup_ui()
        if self.is_edit:
            self._populate_fields()

    def _setup_ui(self) -> None:
        layout = QVBoxLayout(self)
        layout.setContentsMargins(22, 22, 22, 22)
        layout.setSpacing(12)

        # Fix #18: reuse title computed in __init__, no duplicate computation
        self.lbl_title = QLabel(self._title_text)
        self.lbl_title.setStyleSheet("color: #00f3ff; font-weight: 900; font-size: 15px; letter-spacing: 1px;")
        layout.addWidget(self.lbl_title)

        # Server Name
        self.lbl_conn = QLabel(t("lbl_conn_name"))
        layout.addWidget(self.lbl_conn)
        self.txt_name = QLineEdit()
        self.txt_name.setPlaceholderText(t("placeholder_conn_name"))
        layout.addWidget(self.txt_name)

        # Host & Port
        host_port_layout = QHBoxLayout()
        host_port_layout.setSpacing(10)

        v_host = QVBoxLayout()
        self.lbl_host_field = QLabel(t("lbl_host"))
        v_host.addWidget(self.lbl_host_field)
        self.txt_host = QLineEdit()
        self.txt_host.setPlaceholderText(t("placeholder_host"))
        v_host.addWidget(self.txt_host)
        host_port_layout.addLayout(v_host, 3)

        v_port = QVBoxLayout()
        self.lbl_port_field = QLabel(t("lbl_port"))
        v_port.addWidget(self.lbl_port_field)
        self.spin_port = QSpinBox()
        self.spin_port.setRange(1, 65535)
        self.spin_port.setValue(22)
        v_port.addWidget(self.spin_port)
        host_port_layout.addLayout(v_port, 1)

        layout.addLayout(host_port_layout)

        # Protocol Selector (SSH / RDP)
        proto_layout = QHBoxLayout()
        self.lbl_proto = QLabel(t("protocol_label"))
        self.lbl_proto.setStyleSheet("font-weight: bold; color: #00f3ff;")
        proto_layout.addWidget(self.lbl_proto)

        self.cmb_proto = QComboBox()
        self.cmb_proto.addItem(t("proto_ssh"), "ssh")
        self.cmb_proto.addItem(t("proto_rdp"), "rdp")
        self.cmb_proto.currentIndexChanged.connect(self._on_protocol_changed)
        proto_layout.addWidget(self.cmb_proto, 1)
        layout.addLayout(proto_layout)

        # Username & Group
        user_grp_layout = QHBoxLayout()
        user_grp_layout.setSpacing(10)

        v_user = QVBoxLayout()
        self.lbl_user_field = QLabel(t("lbl_user"))
        v_user.addWidget(self.lbl_user_field)
        self.txt_user = QLineEdit()
        self.txt_user.setPlaceholderText("root")
        self.txt_user.setText("root")
        v_user.addWidget(self.txt_user)
        user_grp_layout.addLayout(v_user, 1)

        v_grp = QVBoxLayout()
        self.lbl_group_field = QLabel(t("lbl_group"))
        v_grp.addWidget(self.lbl_group_field)
        self.cmb_group = QComboBox()
        self.cmb_group.setEditable(True)
        for g in self.groups:
            self.cmb_group.addItem(g)
        v_grp.addWidget(self.cmb_group)
        user_grp_layout.addLayout(v_grp, 1)

        layout.addLayout(user_grp_layout)

        # RDP Specific Settings Container (Domain, Password, Mode)
        self.rdp_container = QFrame()
        self.rdp_container.setStyleSheet("""
            QFrame {
                background-color: #0f111a;
                border: 1px solid #20283e;
                border-radius: 6px;
                padding: 6px;
            }
        """)
        rdp_layout = QVBoxLayout(self.rdp_container)
        rdp_layout.setSpacing(8)

        # RDP Domain & Mode
        rdp_row1 = QHBoxLayout()
        v_dom = QVBoxLayout()
        self.lbl_domain_field = QLabel(t("lbl_domain"))
        v_dom.addWidget(self.lbl_domain_field)
        self.txt_domain = QLineEdit()
        self.txt_domain.setPlaceholderText("WORKGROUP")
        v_dom.addWidget(self.txt_domain)
        rdp_row1.addLayout(v_dom, 1)

        v_mode = QVBoxLayout()
        self.lbl_mode_field = QLabel(t("lbl_rdp_mode"))
        v_mode.addWidget(self.lbl_mode_field)
        self.cmb_rdp_mode = QComboBox()
        self.cmb_rdp_mode.addItem(t("rdp_mode_embed"), "embed")
        self.cmb_rdp_mode.addItem(t("rdp_mode_external"), "external")
        v_mode.addWidget(self.cmb_rdp_mode)
        rdp_row1.addLayout(v_mode, 1)
        rdp_layout.addLayout(rdp_row1)

        # RDP Password
        self.lbl_pass_field = QLabel(t("lbl_rdp_password"))
        rdp_layout.addWidget(self.lbl_pass_field)
        self.txt_rdp_pass = QLineEdit()
        self.txt_rdp_pass.setEchoMode(QLineEdit.Password)
        self.txt_rdp_pass.setPlaceholderText("••••••••")
        rdp_layout.addWidget(self.txt_rdp_pass)

        layout.addWidget(self.rdp_container)
        self.rdp_container.hide()  # Hidden by default for SSH

        # Tags
        self.lbl_tags_field = QLabel(t("lbl_tags"))
        layout.addWidget(self.lbl_tags_field)
        self.txt_tags = QLineEdit()
        self.txt_tags.setPlaceholderText(t("placeholder_tags"))
        layout.addWidget(self.txt_tags)

        # Color Badge & Ping Test Row
        action_row = QHBoxLayout()
        action_row.setSpacing(10)

        self.btn_color = QPushButton(t("btn_badge_color"))
        self.selected_color = "#00f3ff"
        self._update_color_btn()
        self.btn_color.clicked.connect(self._pick_color)
        action_row.addWidget(self.btn_color)

        self.btn_test = QPushButton(t("btn_test_ping"))
        self.btn_test.clicked.connect(self._test_connection)
        action_row.addWidget(self.btn_test)

        self.lbl_ping_res = QLabel("")
        self.lbl_ping_res.setStyleSheet("font-size: 11px; font-weight: bold;")
        action_row.addWidget(self.lbl_ping_res, 1)

        layout.addLayout(action_row)

        # Notes
        self.lbl_notes_field = QLabel(t("lbl_notes"))
        layout.addWidget(self.lbl_notes_field)
        self.txt_notes = QTextEdit()
        self.txt_notes.setFixedHeight(55)
        self.txt_notes.setPlaceholderText(t("placeholder_notes"))
        layout.addWidget(self.txt_notes)

        # Buttons
        btn_box = QHBoxLayout()
        btn_box.setSpacing(10)

        self.btn_cancel = QPushButton(t("btn_cancel"))
        self.btn_cancel.clicked.connect(self.reject)
        btn_box.addWidget(self.btn_cancel)

        self.btn_save = QPushButton(t("btn_save_node"))
        self.btn_save.setObjectName("PrimaryButton")
        self.btn_save.clicked.connect(self._validate_and_accept)
        btn_box.addWidget(self.btn_save)

        layout.addLayout(btn_box)

    def _update_color_btn(self) -> None:
        """Applies chosen color to badge picker button."""
        self.btn_color.setStyleSheet(f"""
            QPushButton {{
                background-color: #161928;
                color: {self.selected_color};
                border: 1px solid {self.selected_color};
                font-weight: bold;
            }}
        """)

    def _pick_color(self) -> None:
        col = QColorDialog.getColor(QColor(self.selected_color), self, "Select Badge Color")
        if col.isValid():
            self.selected_color = col.name()
            self._update_color_btn()

    def _test_connection(self) -> None:
        host = self.txt_host.text().strip()
        port = self.spin_port.value()
        if not host:
            self.lbl_ping_res.setText(t("err_enter_host_first"))
            self.lbl_ping_res.setStyleSheet("color: #ff0055;")
            return

        self.lbl_ping_res.setText(t("ping_testing"))
        self.lbl_ping_res.setStyleSheet("color: #ffaa00;")
        QApplication.processEvents()

        is_open, lat = check_tcp_port(host, port, timeout=2.0)
        if is_open:
            self.lbl_ping_res.setText(t("ping_online", lat=lat))
            self.lbl_ping_res.setStyleSheet("color: #00ff66;")
        else:
            self.lbl_ping_res.setText(t("ping_offline_timeout"))
            self.lbl_ping_res.setStyleSheet("color: #ff0055;")

    def _on_protocol_changed(self, index: int) -> None:
        proto = self.cmb_proto.currentData()
        if proto == "rdp":
            self.rdp_container.show()
            if self.spin_port.value() == 22:
                self.spin_port.setValue(3389)
            if self.txt_user.text().strip() in ("root", ""):
                self.txt_user.setText("Administrator")
        else:
            self.rdp_container.hide()
            if self.spin_port.value() == 3389:
                self.spin_port.setValue(22)
            if self.txt_user.text().strip() in ("Administrator", ""):
                self.txt_user.setText("root")

    def _populate_fields(self) -> None:
        self.txt_name.setText(self.server_data.get("name", ""))
        self.txt_host.setText(self.server_data.get("host", ""))
        
        # Protocol
        proto = self.server_data.get("protocol", "ssh")
        proto_idx = self.cmb_proto.findData(proto)
        if proto_idx >= 0:
            self.cmb_proto.setCurrentIndex(proto_idx)
        else:
            self.cmb_proto.setCurrentIndex(0)
            
        default_port = 3389 if proto == "rdp" else 22
        self.spin_port.setValue(int(self.server_data.get("port", default_port)))
        self.txt_user.setText(self.server_data.get("user", "Administrator" if proto == "rdp" else "root"))
        
        # RDP specific fields
        self.txt_domain.setText(self.server_data.get("domain", ""))
        self.txt_rdp_pass.setText(self.server_data.get("password", ""))
        rdp_mode = self.server_data.get("rdp_settings", {}).get("mode", "embed")
        mode_idx = self.cmb_rdp_mode.findData(rdp_mode)
        if mode_idx >= 0:
            self.cmb_rdp_mode.setCurrentIndex(mode_idx)

        group = self.server_data.get("group", "Default")
        idx = self.cmb_group.findText(group)
        if idx >= 0:
            self.cmb_group.setCurrentIndex(idx)
        else:
            self.cmb_group.setCurrentText(group)
        tags = self.server_data.get("tags", [])
        self.txt_tags.setText(", ".join(tags))
        self.selected_color = self.server_data.get("color", "#00f3ff")
        self._update_color_btn()
        self.txt_notes.setPlainText(self.server_data.get("notes", ""))

    def _validate_and_accept(self) -> None:
        host = self.txt_host.text().strip()
        if not host:
            QMessageBox.warning(self, t("err_validation_title"), t("err_host_required"))
            return

        proto = self.cmb_proto.currentData() or "ssh"
        name = self.txt_name.text().strip() or f"{self.txt_user.text().strip()}@{host}"
        user = self.txt_user.text().strip() or ("Administrator" if proto == "rdp" else "root")
        group = self.cmb_group.currentText().strip() or "Default"
        raw_tags = self.txt_tags.text().split(",")
        # Fix #3: use 'tag' as loop variable to avoid shadowing the t() translation function
        tags = [tag.strip() for tag in raw_tags if tag.strip()]

        self.result_data = {
            "name": name,
            "protocol": proto,
            "host": host,
            "port": self.spin_port.value(),
            "user": user,
            "group": group,
            "tags": tags,
            "color": self.selected_color,
            "notes": self.txt_notes.toPlainText().strip()
        }

        if proto == "rdp":
            self.result_data["domain"] = self.txt_domain.text().strip()
            self.result_data["password"] = self.txt_rdp_pass.text()
            self.result_data["rdp_settings"] = {
                "mode": self.cmb_rdp_mode.currentData() or "embed",
                "smart_sizing": True
            }

        self.accept()

    def get_data(self) -> Dict[str, Any]:
        return getattr(self, "result_data", {})


class PasswordPromptDialog(QDialog):
    """Cyberpunk dialog when SSH Key authentication fails (One-time password for key deployment)."""

    def __init__(self, host: str, user: str, port: int, parent=None):
        super().__init__(parent)
        self.host = host
        self.user = user
        self.port = port
        self.password = ""
        self.username = user

        self.setWindowTitle("AUTHENTICATION REQUIRED // KEY DEPLOYMENT")
        self.setFixedWidth(460)
        self.setStyleSheet("""
            QDialog {
                background-color: #0a0b10;
                border: 1px solid #ffaa00;
            }
            QLabel {
                color: #8e9cb5;
                font-size: 12px;
            }
        """)

        self._setup_ui()

    def _setup_ui(self) -> None:
        layout = QVBoxLayout(self)
        layout.setContentsMargins(22, 22, 22, 22)
        layout.setSpacing(12)

        # Header Badge
        lbl_head = QLabel(t("pwd_dlg_badge"))
        lbl_head.setStyleSheet("color: #ffaa00; font-weight: bold; font-size: 13px; letter-spacing: 0.5px;")
        layout.addWidget(lbl_head)

        lbl_desc = QLabel(t("pwd_dlg_desc", host=self.host, port=self.port))
        lbl_desc.setWordWrap(True)
        lbl_desc.setStyleSheet("color: #e4ecff; font-size: 12px; line-height: 1.4;")
        layout.addWidget(lbl_desc)

        # Username Input
        layout.addWidget(QLabel(t("lbl_user")))
        self.txt_user = QLineEdit()
        self.txt_user.setText(self.user)
        layout.addWidget(self.txt_user)

        # Password Input
        layout.addWidget(QLabel(t("lbl_password")))
        self.txt_pass = QLineEdit()
        self.txt_pass.setEchoMode(QLineEdit.Password)
        self.txt_pass.setPlaceholderText(t("placeholder_password"))
        layout.addWidget(self.txt_pass)

        # Show password toggle
        self.btn_show_pass = QPushButton(t("btn_show_pass"))
        self.btn_show_pass.setCheckable(True)
        self.btn_show_pass.setFixedHeight(22)
        self.btn_show_pass.setStyleSheet("font-size: 11px; color: #8e9cb5;")
        self.btn_show_pass.toggled.connect(self._toggle_password_visibility)
        layout.addWidget(self.btn_show_pass)

        # Buttons
        btn_layout = QHBoxLayout()
        btn_layout.setSpacing(10)

        self.btn_cancel = QPushButton(t("btn_cancel"))
        self.btn_cancel.clicked.connect(self.reject)
        btn_layout.addWidget(self.btn_cancel)

        self.btn_deploy = QPushButton(t("btn_deploy_connect"))
        self.btn_deploy.setObjectName("PrimaryButton")
        self.btn_deploy.clicked.connect(self._on_deploy_clicked)
        btn_layout.addWidget(self.btn_deploy)

        layout.addLayout(btn_layout)

    def _toggle_password_visibility(self, checked: bool) -> None:
        if checked:
            self.txt_pass.setEchoMode(QLineEdit.Normal)
            self.btn_show_pass.setText(t("btn_hide_pass"))
        else:
            self.txt_pass.setEchoMode(QLineEdit.Password)
            self.btn_show_pass.setText(t("btn_show_pass"))

    def _on_deploy_clicked(self) -> None:
        pwd = self.txt_pass.text()
        user = self.txt_user.text().strip()
        if not user or not pwd:
            QMessageBox.warning(self, t("err_validation_title"), t("err_user_pass_required"))
            return

        self.password = pwd
        self.username = user
        self.accept()

    def get_credentials(self) -> tuple:
        return self.username, self.password


class KeyPassphraseDialog(QDialog):
    """Modal for unlocking passphrase-protected private keys."""

    def __init__(self, key_path: str, parent=None):
        super().__init__(parent)
        self.key_path = key_path
        self.passphrase = ""

        self.setWindowTitle(t("passphrase_title"))
        self.setFixedWidth(440)
        self.setStyleSheet("""
            QDialog {
                background-color: #0a0b10;
                border: 1px solid #00f3ff;
            }
            QLabel {
                color: #8e9cb5;
                font-size: 12px;
            }
        """)

        self._setup_ui()

    def _setup_ui(self) -> None:
        layout = QVBoxLayout(self)
        layout.setContentsMargins(22, 22, 22, 22)
        layout.setSpacing(12)

        lbl_head = QLabel(t("passphrase_title"))
        lbl_head.setStyleSheet("color: #00f3ff; font-weight: bold; font-size: 13px;")
        layout.addWidget(lbl_head)

        lbl_desc = QLabel(t("passphrase_desc", path=os.path.basename(self.key_path)))
        lbl_desc.setWordWrap(True)
        lbl_desc.setStyleSheet("color: #e4ecff; font-size: 12px;")
        layout.addWidget(lbl_desc)

        layout.addWidget(QLabel(t("passphrase_label")))
        self.txt_pass = QLineEdit()
        self.txt_pass.setEchoMode(QLineEdit.Password)
        self.txt_pass.setPlaceholderText(t("placeholder_key_passphrase"))
        layout.addWidget(self.txt_pass)

        btn_box = QHBoxLayout()
        btn_cancel = QPushButton(t("btn_cancel"))
        btn_cancel.clicked.connect(self.reject)
        btn_box.addWidget(btn_cancel)

        btn_ok = QPushButton(t("btn_unlock"))
        btn_ok.setObjectName("PrimaryButton")
        btn_ok.clicked.connect(self._on_unlock)
        btn_box.addWidget(btn_ok)

        layout.addLayout(btn_box)

    def _on_unlock(self) -> None:
        self.passphrase = self.txt_pass.text()
        self.accept()

    def get_passphrase(self) -> str:
        return self.passphrase


class KeyManagerDialog(QDialog):
    """Visualizer & Manager for local ED25519 SSH Keys with Passphrase support."""

    def __init__(self, key_manager: SSHKeyManager, parent=None):
        super().__init__(parent)
        self.key_manager = key_manager
        self.setWindowTitle(t("km_title"))
        self.setFixedWidth(540)
        self.setStyleSheet("""
            QDialog {
                background-color: #0a0b10;
                border: 1px solid #00f3ff;
            }
            QLabel {
                color: #8e9cb5;
                font-size: 12px;
            }
        """)

        self._setup_ui()
        self._load_key_data()

    def _setup_ui(self) -> None:
        layout = QVBoxLayout(self)
        layout.setContentsMargins(22, 22, 22, 22)
        layout.setSpacing(12)

        lbl_head = QLabel(t("km_title"))
        lbl_head.setStyleSheet("color: #00f3ff; font-weight: 900; font-size: 15px; letter-spacing: 1px;")
        layout.addWidget(lbl_head)

        # Key Status Frame
        info_frame = QFrame()
        info_frame.setStyleSheet("background: #0f111a; border: 1px solid #1c2338; border-radius: 6px; padding: 10px;")
        info_layout = QVBoxLayout(info_frame)
        info_layout.setSpacing(6)

        self.lbl_algo = QLabel("Algorithm: ED25519 (High Security, Fast)")
        self.lbl_algo.setStyleSheet("color: #00ff66; font-weight: bold;")
        info_layout.addWidget(self.lbl_algo)

        self.lbl_enc_status = QLabel("Encryption: Unencrypted (No Passphrase)")
        self.lbl_enc_status.setStyleSheet("color: #ffaa00; font-size: 11px;")
        info_layout.addWidget(self.lbl_enc_status)

        self.lbl_path = QLabel()
        self.lbl_path.setStyleSheet("color: #8e9cb5; font-family: 'Consolas', monospace; font-size: 11px;")
        info_layout.addWidget(self.lbl_path)

        self.lbl_fp = QLabel()
        self.lbl_fp.setStyleSheet("color: #b026ff; font-family: 'Consolas', monospace; font-size: 11px; font-weight: bold;")
        info_layout.addWidget(self.lbl_fp)

        layout.addWidget(info_frame)

        # Public Key Content
        layout.addWidget(QLabel(t("km_pub_key_label")))
        self.txt_pub = QTextEdit()
        self.txt_pub.setFixedHeight(85)
        self.txt_pub.setReadOnly(True)
        self.txt_pub.setStyleSheet("font-family: 'Consolas', monospace; font-size: 11px; color: #00f3ff; background: #0c0d14;")
        layout.addWidget(self.txt_pub)

        # Passphrase field for new key generation (Task 6)
        pass_frame = QFrame()
        pass_frame.setStyleSheet("background: #0d0f18; border: 1px dashed #20283e; border-radius: 6px; padding: 8px;")
        pass_layout = QVBoxLayout(pass_frame)
        pass_layout.setSpacing(6)

        pass_layout.addWidget(QLabel(t("km_protect_passphrase")))
        self.txt_new_passphrase = QLineEdit()
        self.txt_new_passphrase.setEchoMode(QLineEdit.Password)
        self.txt_new_passphrase.setPlaceholderText(t("km_passphrase_placeholder"))
        pass_layout.addWidget(self.txt_new_passphrase)
        layout.addWidget(pass_frame)

        # Action Buttons
        btn_grid = QHBoxLayout()
        btn_grid.setSpacing(8)

        self.btn_copy = QPushButton(t("btn_copy_pub"))
        self.btn_copy.setObjectName("PrimaryButton")
        self.btn_copy.clicked.connect(self._copy_pub_key)
        btn_grid.addWidget(self.btn_copy)

        self.btn_open_folder = QPushButton(t("btn_open_folder"))
        self.btn_open_folder.clicked.connect(self._open_ssh_folder)
        btn_grid.addWidget(self.btn_open_folder)

        self.btn_regen = QPushButton(t("btn_regen"))
        self.btn_regen.setObjectName("DangerButton")
        self.btn_regen.clicked.connect(self._regenerate_key)
        btn_grid.addWidget(self.btn_regen)

        layout.addLayout(btn_grid)

        # Close
        btn_close = QPushButton(t("btn_close"))
        btn_close.clicked.connect(self.accept)
        layout.addWidget(btn_close)

    def _load_key_data(self) -> None:
        info = self.key_manager.ensure_keypair()
        self.lbl_algo.setText(f"Key Algorithm: {info.key_type} (Active)")
        if info.is_encrypted:
            self.lbl_enc_status.setText("🔐 Security: Passphrase Protected (Encrypted)")
            self.lbl_enc_status.setStyleSheet("color: #00ff66; font-size: 11px; font-weight: bold;")
        else:
            self.lbl_enc_status.setText("🔓 Security: Unencrypted (No Passphrase)")
            self.lbl_enc_status.setStyleSheet("color: #ffaa00; font-size: 11px;")

        self.lbl_path.setText(f"Path: {info.public_path}")
        self.lbl_fp.setText(f"Fingerprint: {info.fingerprint}")
        self.txt_pub.setPlainText(info.public_key_content)

    def _copy_pub_key(self) -> None:
        clipboard = QApplication.clipboard()
        clipboard.setText(self.txt_pub.toPlainText().strip())
        self.btn_copy.setText("✓ COPIED!")
        self.btn_copy.setStyleSheet("background: #00ff66; color: #0a0b10; font-weight: bold;")

    def _open_ssh_folder(self) -> None:
        ssh_dir = get_ssh_dir()
        try:
            if os.name == "nt":
                os.startfile(ssh_dir)
            else:
                subprocess.Popen(["xdg-open", ssh_dir])
        except Exception as e:
            QMessageBox.warning(self, "Error", f"Could not open directory: {e}")

    def _regenerate_key(self) -> None:
        passphrase = self.txt_new_passphrase.text().strip() or None
        msg = t("km_regen_confirm_msg")
        if passphrase:
            msg += t("km_regen_enc_note")
        else:
            msg += t("km_regen_noenc_note")

        reply = QMessageBox.question(self, t("km_regen_confirm_title"), msg, QMessageBox.Yes | QMessageBox.No)
        if reply == QMessageBox.Yes:
            self.key_manager.generate_ed25519_keypair(passphrase=passphrase)
            self._load_key_data()
            self.txt_new_passphrase.clear()
            QMessageBox.information(self, t("km_regen_success_title"), t("km_regen_success_msg"))


class AddSnippetDialog(QDialog):
    """Modal for creating custom command snippets."""

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle(t("snippet_add_window_title"))
        self.setFixedWidth(420)
        self.setStyleSheet("""
            QDialog {
                background-color: #0a0b10;
                border: 1px solid #00f3ff;
            }
            QLabel {
                color: #8e9cb5;
                font-size: 12px;
            }
        """)

        self._setup_ui()

    def _setup_ui(self) -> None:
        layout = QVBoxLayout(self)
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(12)

        lbl_head = QLabel(t("snippet_add_header"))
        lbl_head.setStyleSheet("color: #00f3ff; font-weight: bold; font-size: 14px;")
        layout.addWidget(lbl_head)

        layout.addWidget(QLabel(t("snippet_name_label")))
        self.txt_name = QLineEdit()
        self.txt_name.setPlaceholderText(t("placeholder_snippet_name"))
        layout.addWidget(self.txt_name)

        layout.addWidget(QLabel(t("snippet_cmd_label")))
        self.txt_cmd = QTextEdit()
        self.txt_cmd.setFixedHeight(70)
        self.txt_cmd.setPlaceholderText(t("placeholder_snippet_cmd"))
        layout.addWidget(self.txt_cmd)

        btn_box = QHBoxLayout()
        btn_cancel = QPushButton(t("btn_cancel"))
        btn_cancel.clicked.connect(self.reject)
        btn_box.addWidget(btn_cancel)

        btn_save = QPushButton(t("btn_add_snippet"))
        btn_save.setObjectName("PrimaryButton")
        btn_save.clicked.connect(self._validate_and_save)
        btn_box.addWidget(btn_save)

        layout.addLayout(btn_box)

    def _validate_and_save(self) -> None:
        name = self.txt_name.text().strip()
        cmd = self.txt_cmd.toPlainText().strip()
        if not name or not cmd:
            QMessageBox.warning(self, t("err_validation_title"), t("err_snippet_empty"))
            return
        if not cmd.endswith("\n"):
            cmd += "\n"
        self.snippet_name = name
        self.snippet_cmd = cmd
        self.accept()

    def get_data(self) -> tuple:
        return getattr(self, "snippet_name", ""), getattr(self, "snippet_cmd", "")


class SnippetManagerDialog(QDialog):
    """
    Comprehensive Modal for Managing Command Snippets:
    - View list of all active snippets
    - Select and edit snippet name and command
    - Add new snippets
    - Delete existing snippets with confirmation
    """
    snippets_updated = Signal()

    def __init__(self, config_manager, parent=None):
        super().__init__(parent)
        self.config_manager = config_manager
        self.setWindowTitle(t("snippet_mgr_title"))
        self.resize(680, 440)
        self.setStyleSheet("""
            QDialog {
                background-color: #0a0b10;
                border: 1px solid #00f3ff;
            }
            QLabel {
                color: #8e9cb5;
                font-size: 12px;
            }
            QListWidget {
                background-color: #0f111a;
                border: 1px solid #1c2338;
                border-radius: 6px;
                color: #e4ecff;
                font-family: 'Consolas', monospace;
                font-size: 12px;
                padding: 4px;
            }
            QListWidget::item {
                padding: 8px 10px;
                border-radius: 4px;
                margin-bottom: 2px;
            }
            QListWidget::item:selected {
                background-color: #1a2238;
                color: #00f3ff;
                border-left: 3px solid #00f3ff;
            }
            QListWidget::item:hover {
                background-color: #141724;
            }
        """)

        self._selected_snippet_name: Optional[str] = None
        self._setup_ui()
        self._load_snippets_list()

    def _setup_ui(self) -> None:
        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(20, 20, 20, 20)
        main_layout.setSpacing(14)

        # Header
        lbl_head = QLabel(t("snippet_mgr_header"))
        lbl_head.setStyleSheet("color: #00f3ff; font-weight: 900; font-size: 15px; letter-spacing: 1px;")
        main_layout.addWidget(lbl_head)

        # Content Splitter (Left: List, Right: Form)
        body_layout = QHBoxLayout()
        body_layout.setSpacing(14)

        # Left Column: List and New button
        left_col = QVBoxLayout()
        left_col.setSpacing(8)

        self.list_snippets = QListWidget()
        self.list_snippets.currentItemChanged.connect(self._on_item_selected)
        left_col.addWidget(self.list_snippets, 1)

        self.btn_new = QPushButton(t("btn_new_snippet"))
        self.btn_new.setStyleSheet("""
            QPushButton {
                background-color: #121522;
                color: #00f3ff;
                border: 1px dashed #00f3ff;
                border-radius: 4px;
                padding: 6px;
                font-weight: bold;
                font-size: 11px;
            }
            QPushButton:hover {
                background-color: #00f3ff;
                color: #0a0b10;
            }
        """)
        self.btn_new.clicked.connect(self._start_new_snippet)
        left_col.addWidget(self.btn_new)

        body_layout.addLayout(left_col, 2)

        # Right Column: Editor Form
        right_frame = QFrame()
        right_frame.setStyleSheet("""
            QFrame {
                background-color: #0f111a;
                border: 1px solid #1c2338;
                border-radius: 6px;
                padding: 10px;
            }
        """)
        form_layout = QVBoxLayout(right_frame)
        form_layout.setSpacing(10)

        self.lbl_form_mode = QLabel("EDIT SNIPPET")
        self.lbl_form_mode.setStyleSheet("color: #00f3ff; font-weight: bold; font-size: 12px;")
        form_layout.addWidget(self.lbl_form_mode)

        form_layout.addWidget(QLabel(t("snippet_name_label")))
        self.txt_name = QLineEdit()
        self.txt_name.setPlaceholderText(t("placeholder_snippet_name"))
        form_layout.addWidget(self.txt_name)

        form_layout.addWidget(QLabel(t("snippet_cmd_label")))
        self.txt_cmd = QTextEdit()
        self.txt_cmd.setPlaceholderText(t("placeholder_snippet_cmd"))
        self.txt_cmd.setFixedHeight(120)
        self.txt_cmd.setStyleSheet("font-family: 'Consolas', monospace; font-size: 11px;")
        form_layout.addWidget(self.txt_cmd)

        # Action buttons in form
        btn_row = QHBoxLayout()
        btn_row.setSpacing(8)

        self.btn_del = QPushButton(t("btn_delete"))
        self.btn_del.setObjectName("DangerButton")
        self.btn_del.setFixedHeight(32)
        self.btn_del.clicked.connect(self._delete_current_snippet)
        btn_row.addWidget(self.btn_del)

        self.btn_save = QPushButton(t("btn_save_snippet"))
        self.btn_save.setObjectName("PrimaryButton")
        self.btn_save.setFixedHeight(32)
        self.btn_save.clicked.connect(self._save_current_snippet)
        btn_row.addWidget(self.btn_save, 1)

        form_layout.addLayout(btn_row)
        form_layout.addStretch()

        body_layout.addWidget(right_frame, 3)
        main_layout.addLayout(body_layout, 1)

        # Bottom Bar: Close Button
        bottom_bar = QHBoxLayout()
        bottom_bar.addStretch()
        btn_close = QPushButton(t("btn_close"))
        btn_close.setFixedWidth(100)
        btn_close.clicked.connect(self.accept)
        bottom_bar.addWidget(btn_close)
        main_layout.addLayout(bottom_bar)

    def _load_snippets_list(self) -> None:
        self.list_snippets.clear()
        snippets = self.config_manager.get_snippets()
        for s in snippets:
            name = s.get("name", "")
            cmd = s.get("command", "").strip()
            item = QListWidgetItem(f"⚡ {name}")
            item.setData(Qt.UserRole, s)
            self.list_snippets.addItem(item)

        if self.list_snippets.count() > 0:
            self.list_snippets.setCurrentRow(0)
        else:
            self._start_new_snippet()

    def _on_item_selected(self, current: Optional[QListWidgetItem], previous=None) -> None:
        if not current:
            return
        data = current.data(Qt.UserRole)
        if data:
            self._selected_snippet_name = data.get("name", "")
            self.txt_name.setText(self._selected_snippet_name)
            self.txt_cmd.setPlainText(data.get("command", ""))
            self.lbl_form_mode.setText(f"EDIT // {self._selected_snippet_name.upper()}")
            self.btn_del.setEnabled(True)

    def _start_new_snippet(self) -> None:
        self._selected_snippet_name = None
        self.list_snippets.clearSelection()
        self.txt_name.clear()
        self.txt_cmd.clear()
        self.lbl_form_mode.setText("+ NEW SNIPPET")
        self.btn_del.setEnabled(False)
        self.txt_name.setFocus()

    def _save_current_snippet(self) -> None:
        name = self.txt_name.text().strip()
        cmd = self.txt_cmd.toPlainText().strip()
        if not name or not cmd:
            QMessageBox.warning(self, t("err_validation_title"), t("err_snippet_empty"))
            return
        if not cmd.endswith("\n"):
            cmd += "\n"

        if self._selected_snippet_name:
            # Updating existing snippet
            self.config_manager.update_snippet(self._selected_snippet_name, name, cmd)
            log_info(f"Snippet '{self._selected_snippet_name}' updated to '{name}'.")
        else:
            # Adding new snippet
            self.config_manager.add_snippet(name, cmd)
            log_info(f"New snippet '{name}' created.")

        self.snippets_updated.emit()
        self._load_snippets_list()

        # Reselect updated item
        for i in range(self.list_snippets.count()):
            item = self.list_snippets.item(i)
            if item and item.data(Qt.UserRole).get("name") == name:
                self.list_snippets.setCurrentItem(item)
                break

    def _delete_current_snippet(self) -> None:
        if not self._selected_snippet_name:
            return
        reply = QMessageBox.question(
            self,
            t("confirm_del_snippet_title"),
            t("confirm_del_snippet_msg", name=self._selected_snippet_name),
            QMessageBox.Yes | QMessageBox.No
        )
        if reply == QMessageBox.Yes:
            self.config_manager.delete_snippet(self._selected_snippet_name)
            log_info(f"Snippet '{self._selected_snippet_name}' deleted.")
            self.snippets_updated.emit()
            self._load_snippets_list()


class CyberLogViewerDialog(QDialog):
    """
    Futuristic HUD Modal for viewing application logs in real-time.
    Supports refresh, clear log, and opening the log folder.
    """

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle(t("log_viewer_title"))
        self.resize(760, 520)
        self.setStyleSheet("""
            QDialog {
                background-color: #0a0b10;
                border: 1px solid #00f3ff;
            }
            QLabel {
                color: #8e9cb5;
                font-size: 12px;
            }
            QPlainTextEdit {
                background-color: #0d0e16;
                color: #00ff66;
                border: 1px solid #1c2338;
                border-radius: 6px;
                font-family: 'Consolas', monospace;
                font-size: 11px;
                line-height: 1.4;
                padding: 10px;
            }
        """)

        self._setup_ui()
        self._reload_logs()

    def _setup_ui(self) -> None:
        layout = QVBoxLayout(self)
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(12)

        # Header Bar
        top_bar = QHBoxLayout()
        lbl_head = QLabel(t("log_viewer_title"))
        lbl_head.setStyleSheet("color: #00f3ff; font-weight: 900; font-size: 15px; letter-spacing: 1px;")
        top_bar.addWidget(lbl_head)
        top_bar.addStretch()

        self.btn_refresh = QPushButton(t("btn_refresh_logs"))
        self.btn_refresh.clicked.connect(self._reload_logs)
        top_bar.addWidget(self.btn_refresh)

        self.btn_clear = QPushButton(t("btn_clear_logs"))
        self.btn_clear.clicked.connect(self._clear_logs)
        top_bar.addWidget(self.btn_clear)

        self.btn_folder = QPushButton(t("btn_open_log_folder"))
        self.btn_folder.clicked.connect(self._open_log_folder)
        top_bar.addWidget(self.btn_folder)

        layout.addLayout(top_bar)

        # Log Text Area
        self.txt_logs = QPlainTextEdit()
        self.txt_logs.setReadOnly(True)
        layout.addWidget(self.txt_logs, 1)

        # Bottom Close Button
        bot_bar = QHBoxLayout()
        bot_bar.addStretch()
        btn_close = QPushButton(t("btn_close"))
        btn_close.setFixedWidth(100)
        btn_close.clicked.connect(self.accept)
        bot_bar.addWidget(btn_close)
        layout.addLayout(bot_bar)

    def _reload_logs(self) -> None:
        content = get_log_contents()
        self.txt_logs.setPlainText(content)
        # Scroll to bottom
        cursor = self.txt_logs.textCursor()
        cursor.movePosition(cursor.End)
        self.txt_logs.setTextCursor(cursor)

    def _clear_logs(self) -> None:
        reply = QMessageBox.question(
            self,
            "Clear Log",
            "Are you sure you want to clear all log entries?",
            QMessageBox.Yes | QMessageBox.No
        )
        if reply == QMessageBox.Yes:
            clear_log_file()
            self._reload_logs()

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
