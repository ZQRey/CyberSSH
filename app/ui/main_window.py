"""
Main Window for CyberSSH.
Features:
- Custom Frameless Window Architecture with drag-to-move & window controls
- Multi-Tabbed SSH Terminal Sessions with Ctrl+Tab switching
- Responsive Sidebar with QSplitter (min-width 280px)
- Dynamic On-The-Fly Theme Switching (Cyan, Purple, Green) with glowing CONNECT buttons
- Full Trilingual Localization (English, Russian, Kazakh)
- SSH Key Manager with Passphrase Protection support
- Real-Time Latency Ping Monitor
- Robust Error Handling and Logging for all modal dialogs
"""
import os
import sys
import time
import traceback
from typing import Dict, Any, Optional, List

from PySide6.QtCore import Qt, QTimer, Signal, Slot, QEvent
from PySide6.QtWidgets import (
    QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, QLabel,
    QLineEdit, QPushButton, QComboBox, QScrollArea, QTabWidget,
    QFrame, QSplitter, QMessageBox, QTabBar, QApplication
)
from PySide6.QtGui import QIcon, QFont, QColor, QKeySequence, QShortcut

from app.config_manager import ConfigManager
from app.ssh_key_manager import SSHKeyManager
from app.ssh_connector import (
    SSHConnector, SSHSession,
    SSHAuthRequiredException, SSHKeyPassphraseRequiredException
)
from app.server_monitor import ServerMonitor
from app.ui.styles import THEMES, get_theme_stylesheet, get_theme_palette
from app.ui.toast import show_toast
from app.ui.title_bar import CyberTitleBar
from app.ui.server_card import ServerCard
from app.ui.terminal_widget import CyberTerminalWidget
from app.ui.snippets_bar import SnippetsBar
from app.ui.dialogs import (
    AddEditServerDialog, PasswordPromptDialog,
    KeyPassphraseDialog, KeyManagerDialog, AddSnippetDialog
)
from app.i18n import I18n, t


class CyberMainWindow(QMainWindow):
    """Futuristic Frameless Main Window for CyberSSH."""

    def __init__(self):
        super().__init__()
        self.setWindowFlags(Qt.FramelessWindowHint | Qt.WindowSystemMenuHint | Qt.WindowMinMaxButtonsHint)
        self.setAttribute(Qt.WA_TranslucentBackground, False)

        self.resize(1280, 820)
        self.setMinimumSize(980, 620)

        # Core Managers
        self.config_manager = ConfigManager()
        self.key_manager = SSHKeyManager()
        self.ssh_connector = SSHConnector(self.key_manager)
        self.server_monitor = ServerMonitor(interval_sec=25, parent=self)

        # Initialize Language
        self.current_lang = self.config_manager.get_language()
        I18n.set_language(self.current_lang)

        # Initialize Theme
        self.current_theme = self.config_manager.get_active_theme()

        # Server card lookup
        self.card_widgets: Dict[str, ServerCard] = {}

        # Apply Theme Stylesheet
        self._apply_theme(self.current_theme, save_config=False)

        self._setup_ui()
        self._setup_shortcuts()
        self._setup_monitor()

        # Check SSH Key & Notify
        QTimer.singleShot(500, self._check_initial_ssh_key)

    def _apply_theme(self, theme_key: str, save_config: bool = True) -> None:
        """Dynamically applies the selected theme across the entire application and updates card buttons."""
        if theme_key not in THEMES:
            theme_key = "cyberpunk_cyan"
        self.current_theme = theme_key
        if save_config:
            self.config_manager.set_active_theme(theme_key)

        p = get_theme_palette(theme_key)
        stylesheet = get_theme_stylesheet(theme_key)
        self.setStyleSheet(stylesheet)

        # Update card button accents
        for card in self.card_widgets.values():
            card.set_theme_accent(p["accent_primary"], p["accent_primary_text"])

        # Update terminal colors
        if hasattr(self, "tab_widget"):
            for i in range(self.tab_widget.count()):
                w = self.tab_widget.widget(i)
                if isinstance(w, CyberTerminalWidget):
                    w.canvas.color_cache = {k: QColor(v) for k, v in p["ansi_colors"].items()}
                    w.canvas.update()

    def _setup_ui(self) -> None:
        self.main_container = QWidget()
        self.main_container.setObjectName("MainContainer")
        self.setCentralWidget(self.main_container)

        root_layout = QVBoxLayout(self.main_container)
        root_layout.setContentsMargins(1, 1, 1, 1)
        root_layout.setSpacing(0)

        # 1. Custom Frameless Title Bar
        self.title_bar = CyberTitleBar(self)
        self.title_bar.set_theme_selection(self.current_theme)
        self.title_bar.set_language_selection(self.current_lang)
        self.title_bar.minimize_clicked.connect(self.showMinimized)
        self.title_bar.maximize_clicked.connect(self._toggle_maximize_restore)
        self.title_bar.close_clicked.connect(self.close)
        self.title_bar.theme_changed.connect(self._on_theme_changed)
        self.title_bar.language_changed.connect(self._on_language_changed)
        self.title_bar.key_manager_clicked.connect(self._open_key_manager)
        self.title_bar.ping_all_clicked.connect(self.server_monitor.ping_all)
        root_layout.addWidget(self.title_bar)

        # 2. Main Horizontal Splitter with Draggable Sidebar
        self.splitter = QSplitter(Qt.Horizontal)
        self.splitter.setHandleWidth(3)
        self.splitter.setStyleSheet("""
            QSplitter::handle {
                background-color: #1c2338;
            }
            QSplitter::handle:hover {
                background-color: #00f3ff;
            }
        """)

        # ---------- Left Responsive Sidebar ----------
        self.sidebar_frame = QFrame()
        self.sidebar_frame.setObjectName("SidebarFrame")
        self.sidebar_frame.setMinimumWidth(280)
        self.sidebar_frame.setMaximumWidth(480)
        side_layout = QVBoxLayout(self.sidebar_frame)
        side_layout.setContentsMargins(12, 12, 12, 12)
        side_layout.setSpacing(10)

        # Search Bar
        self.txt_search = QLineEdit()
        self.txt_search.setPlaceholderText(t("search_placeholder"))
        self.txt_search.textChanged.connect(self._on_search_changed)
        side_layout.addWidget(self.txt_search)

        # Group Selector
        self.cmb_group_filter = QComboBox()
        self.cmb_group_filter.addItem(t("all_groups"))
        for grp in self.config_manager.get_groups():
            self.cmb_group_filter.addItem(grp)
        self.cmb_group_filter.currentTextChanged.connect(self._on_group_filter_changed)
        side_layout.addWidget(self.cmb_group_filter)

        # Transparent Server Cards Scroll Area
        self.server_scroll = QScrollArea()
        self.server_scroll.setWidgetResizable(True)
        self.server_scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarAsNeeded)
        self.server_scroll.setVerticalScrollBarPolicy(Qt.ScrollBarAsNeeded)
        self.server_scroll.setStyleSheet("""
            QScrollArea, QScrollArea > QWidget, QScrollArea > QWidget > QWidget {
                background-color: transparent !important;
                background: transparent !important;
                border: none;
            }
        """)
        self.server_scroll.viewport().setStyleSheet("""
            background-color: transparent !important;
            background: transparent !important;
            border: none;
        """)

        self.server_list_container = QWidget()
        self.server_list_container.setStyleSheet("background: transparent !important;")
        self.server_cards_layout = QVBoxLayout(self.server_list_container)
        self.server_cards_layout.setContentsMargins(0, 0, 4, 0)
        self.server_cards_layout.setSpacing(8)
        self.server_cards_layout.addStretch()

        self.server_scroll.setWidget(self.server_list_container)
        side_layout.addWidget(self.server_scroll, 1)

        # Bottom Add Server Button
        self.btn_add_server = QPushButton(t("add_server_btn"))
        self.btn_add_server.setObjectName("PrimaryButton")
        self.btn_add_server.setFixedHeight(38)
        self.btn_add_server.clicked.connect(self._open_add_server_dialog)
        side_layout.addWidget(self.btn_add_server)

        self.splitter.addWidget(self.sidebar_frame)

        # ---------- Central Terminal Workspace with Tabs ----------
        self.central_area = QWidget()
        center_layout = QVBoxLayout(self.central_area)
        center_layout.setContentsMargins(0, 0, 0, 0)
        center_layout.setSpacing(0)

        # Quick Command Snippets Bar
        self.snippets_bar = SnippetsBar(self)
        self.snippets_bar.set_snippets(self.config_manager.get_snippets())
        self.snippets_bar.snippet_triggered.connect(self._on_snippet_triggered)
        self.snippets_bar.add_snippet_requested.connect(self._open_add_snippet_dialog)
        center_layout.addWidget(self.snippets_bar)

        # Multi-Session Tab Widget
        self.tab_widget = QTabWidget()
        self.tab_widget.setTabsClosable(True)
        self.tab_widget.setMovable(True)
        self.tab_widget.tabCloseRequested.connect(self._on_close_tab_requested)

        # Dashboard Tab
        self.welcome_widget = self._create_welcome_widget()
        self.tab_widget.addTab(self.welcome_widget, t("dashboard_tab"))
        self.tab_widget.tabBar().setTabButton(0, QTabBar.RightSide, None)

        center_layout.addWidget(self.tab_widget, 1)

        self.splitter.addWidget(self.central_area)
        self.splitter.setStretchFactor(0, 0)
        self.splitter.setStretchFactor(1, 1)
        self.splitter.setSizes([320, 960])

        root_layout.addWidget(self.splitter, 1)

        # 3. Status Bar
        self.status_bar = self.statusBar()
        self.lbl_status_sessions = QLabel(t("sessions_status", count=0))
        self.lbl_status_sessions.setStyleSheet("color: #00f3ff; font-weight: bold; margin-left: 10px;")
        self.status_bar.addWidget(self.lbl_status_sessions)

        self.lbl_status_key = QLabel(t("key_status", type="ED25519"))
        self.lbl_status_key.setStyleSheet("color: #8e9cb5; margin-left: 20px;")
        self.status_bar.addWidget(self.lbl_status_key)

        self.lbl_status_monitor = QLabel(t("monitor_status"))
        self.lbl_status_monitor.setStyleSheet("color: #00ff66; margin-left: 20px;")
        self.status_bar.addWidget(self.lbl_status_monitor)

        self._refresh_server_cards()

    def _setup_shortcuts(self) -> None:
        self.shortcut_next_tab = QShortcut(QKeySequence("Ctrl+Tab"), self)
        self.shortcut_next_tab.activated.connect(self._next_tab)

        self.shortcut_prev_tab = QShortcut(QKeySequence("Ctrl+Shift+Tab"), self)
        self.shortcut_prev_tab.activated.connect(self._prev_tab)

    def _next_tab(self) -> None:
        count = self.tab_widget.count()
        if count > 1:
            idx = (self.tab_widget.currentIndex() + 1) % count
            self.tab_widget.setCurrentIndex(idx)

    def _prev_tab(self) -> None:
        count = self.tab_widget.count()
        if count > 1:
            idx = (self.tab_widget.currentIndex() - 1 + count) % count
            self.tab_widget.setCurrentIndex(idx)

    def _toggle_maximize_restore(self) -> None:
        if self.isMaximized():
            self.showNormal()
            self.title_bar.set_maximized_state(False)
        else:
            self.showMaximized()
            self.title_bar.set_maximized_state(True)

    def changeEvent(self, event: QEvent) -> None:
        if event.type() == QEvent.WindowStateChange:
            if hasattr(self, "title_bar"):
                self.title_bar.set_maximized_state(self.isMaximized())
        super().changeEvent(event)

    def _create_welcome_widget(self) -> QWidget:
        widget = QWidget()
        layout = QVBoxLayout(widget)
        layout.setAlignment(Qt.AlignCenter)
        layout.setSpacing(16)

        self.lbl_dash_title = QLabel(t("dashboard_title"))
        self.lbl_dash_title.setStyleSheet("color: #00f3ff; font-size: 23px; font-weight: 900; letter-spacing: 2px;")
        layout.addWidget(self.lbl_dash_title, 0, Qt.AlignCenter)

        self.lbl_dash_sub = QLabel(t("dashboard_sub"))
        self.lbl_dash_sub.setStyleSheet("color: #8e9cb5; font-size: 13px;")
        layout.addWidget(self.lbl_dash_sub, 0, Qt.AlignCenter)

        card = QFrame()
        card.setFixedSize(580, 200)
        card.setStyleSheet("""
            QFrame {
                background-color: #0f111a;
                border: 1px solid #1c2338;
                border-radius: 8px;
                padding: 16px;
            }
        """)
        c_layout = QVBoxLayout(card)
        c_layout.setSpacing(10)

        self.lbl_f1 = QLabel(t("feature_1"))
        self.lbl_f1.setStyleSheet("color: #e4ecff; font-size: 12px;")
        c_layout.addWidget(self.lbl_f1)

        self.lbl_f2 = QLabel(t("feature_2"))
        self.lbl_f2.setStyleSheet("color: #e4ecff; font-size: 12px;")
        c_layout.addWidget(self.lbl_f2)

        self.lbl_f3 = QLabel(t("feature_3"))
        self.lbl_f3.setStyleSheet("color: #e4ecff; font-size: 12px;")
        c_layout.addWidget(self.lbl_f3)

        self.lbl_f4 = QLabel(t("feature_4"))
        self.lbl_f4.setStyleSheet("color: #e4ecff; font-size: 12px;")
        c_layout.addWidget(self.lbl_f4)

        layout.addWidget(card, 0, Qt.AlignCenter)

        self.btn_dash_add = QPushButton(t("btn_quick_add"))
        self.btn_dash_add.setObjectName("PrimaryButton")
        self.btn_dash_add.setFixedSize(240, 38)
        self.btn_dash_add.clicked.connect(self._open_add_server_dialog)
        layout.addWidget(self.btn_dash_add, 0, Qt.AlignCenter)

        return widget

    # ==================== Localization & Themes ====================

    def _on_language_changed(self, lang_code: str) -> None:
        I18n.set_language(lang_code)
        self.config_manager.set_language(lang_code)
        self._retranslate_all_ui()
        show_toast(self, f"Language: {I18n.get_language().upper()}", toast_type="info", duration_ms=2000)

    def _retranslate_all_ui(self) -> None:
        self.title_bar.retranslate_ui()
        self.txt_search.setPlaceholderText(t("search_placeholder"))
        self.btn_add_server.setText(t("add_server_btn"))
        self.snippets_bar.retranslate_ui()

        # Dashboard
        self.tab_widget.setTabText(0, t("dashboard_tab"))
        self.lbl_dash_title.setText(t("dashboard_title"))
        self.lbl_dash_sub.setText(t("dashboard_sub"))
        self.lbl_f1.setText(t("feature_1"))
        self.lbl_f2.setText(t("feature_2"))
        self.lbl_f3.setText(t("feature_3"))
        self.lbl_f4.setText(t("feature_4"))
        self.btn_dash_add.setText(t("btn_quick_add"))

        # Cards
        for card in self.card_widgets.values():
            card.retranslate_ui()

        self._update_session_count()
        self._update_group_filter_combo()

    def _on_theme_changed(self, theme_key: str) -> None:
        self._apply_theme(theme_key, save_config=True)
        show_toast(self, f"Theme: {THEMES[theme_key]['display_name']}", toast_type="info", duration_ms=2000)

    def _setup_monitor(self) -> None:
        self.server_monitor.status_updated.connect(self._on_server_status_updated)
        self.server_monitor.set_servers(self.config_manager.get_servers())
        self.server_monitor.start_monitoring()

    def _check_initial_ssh_key(self) -> None:
        key_info = self.key_manager.ensure_keypair()
        self.lbl_status_key.setText(t("key_status", type=key_info.key_type))

        if key_info.is_newly_generated:
            show_toast(
                self,
                t("toast_new_key_generated"),
                toast_type="success",
                duration_ms=6000
            )

    # ==================== Server List & Filtering ====================

    def _refresh_server_cards(self) -> None:
        for card in self.card_widgets.values():
            card.deleteLater()
        self.card_widgets.clear()

        query = self.txt_search.text()
        group = self.cmb_group_filter.currentText()
        if group == t("all_groups") or group == "All Groups":
            group = "All"

        servers = self.config_manager.search_servers(query=query, group=group)

        while self.server_cards_layout.count() > 1:
            item = self.server_cards_layout.takeAt(0)
            widget = item.widget()
            if widget:
                widget.deleteLater()

        p = get_theme_palette(self.current_theme)
        for srv in servers:
            card = ServerCard(srv, parent=self.server_list_container)
            card.set_theme_accent(p["accent_primary"], p["accent_primary_text"])
            card.connect_clicked.connect(self.connect_to_server)
            card.edit_clicked.connect(self._open_edit_server_dialog)
            card.delete_clicked.connect(self._delete_server)
            card.ping_clicked.connect(self.server_monitor.ping_server_by_id)

            self.card_widgets[srv["id"]] = card
            self.server_cards_layout.insertWidget(self.server_cards_layout.count() - 1, card)

        self.server_monitor.set_servers(self.config_manager.get_servers())

    def _on_search_changed(self, text: str) -> None:
        self._refresh_server_cards()

    def _on_group_filter_changed(self, text: str) -> None:
        self._refresh_server_cards()

    def _on_server_status_updated(self, server_id: str, is_online: bool, latency_ms: float) -> None:
        if server_id in self.card_widgets:
            self.card_widgets[server_id].set_status(is_online, latency_ms)

    # ==================== Server CRUD Dialogs with Robust Logging ====================

    def _open_add_server_dialog(self) -> None:
        """Opens Add Server dialog safely with exception handling and logging."""
        try:
            groups = self.config_manager.get_groups()
            dialog = AddEditServerDialog(groups=groups, parent=self)
            if dialog.exec():
                data = dialog.get_data()
                new_srv = self.config_manager.add_server(data)
                self._update_group_filter_combo()
                self._refresh_server_cards()
                self.server_monitor.ping_server(new_srv)
                show_toast(self, t("toast_server_added", name=new_srv.get('name', 'Server')), toast_type="success")
        except Exception as e:
            print(f"[CyberSSH] Error opening Add Server Dialog: {e}")
            traceback.print_exc()
            show_toast(self, f"Error opening dialog: {e}", toast_type="error")

    def _open_edit_server_dialog(self, server_id: str) -> None:
        """Opens Edit Server dialog safely with exception handling and logging."""
        try:
            srv = self.config_manager.get_server(server_id)
            if not srv:
                return
            groups = self.config_manager.get_groups()
            dialog = AddEditServerDialog(server_data=srv, groups=groups, parent=self)
            if dialog.exec():
                updated_data = dialog.get_data()
                self.config_manager.update_server(server_id, updated_data)
                self._update_group_filter_combo()
                self._refresh_server_cards()
                self.server_monitor.ping_server(updated_data)
                show_toast(self, t("toast_server_updated", name=updated_data.get('name', 'Server')), toast_type="info")
        except Exception as e:
            print(f"[CyberSSH] Error opening Edit Server Dialog for {server_id}: {e}")
            traceback.print_exc()
            show_toast(self, f"Error opening edit dialog: {e}", toast_type="error")

    def _delete_server(self, server_id: str) -> None:
        srv = self.config_manager.get_server(server_id)
        if not srv:
            return
        reply = QMessageBox.question(
            self,
            t("dlg_delete_title"),
            t("dlg_delete_msg", name=srv.get('name', 'Server')),
            QMessageBox.Yes | QMessageBox.No
        )
        if reply == QMessageBox.Yes:
            self.config_manager.delete_server(server_id)
            self._refresh_server_cards()
            show_toast(self, t("toast_server_deleted", name=srv.get('name', 'Server')), toast_type="warning")

    def _update_group_filter_combo(self) -> None:
        current = self.cmb_group_filter.currentText()
        self.cmb_group_filter.blockSignals(True)
        self.cmb_group_filter.clear()
        self.cmb_group_filter.addItem(t("all_groups"))
        for g in self.config_manager.get_groups():
            self.cmb_group_filter.addItem(g)
        idx = self.cmb_group_filter.findText(current)
        if idx >= 0:
            self.cmb_group_filter.setCurrentIndex(idx)
        self.cmb_group_filter.blockSignals(False)

    # ==================== SSH Connection Handling ====================

    def connect_to_server(self, server_id: str, key_passphrase: Optional[str] = None) -> None:
        srv = self.config_manager.get_server(server_id)
        if not srv:
            return

        host = srv.get("host", "127.0.0.1")
        port = int(srv.get("port", 22))
        user = srv.get("user", "root")
        custom_key_path = srv.get("key_path") or None

        show_toast(self, t("toast_connecting_key", user=user, host=host, port=port), toast_type="info", duration_ms=2500)
        QApplication.processEvents()

        try:
            session = self.ssh_connector.connect(
                host=host,
                port=port,
                user=user,
                custom_key_path=custom_key_path,
                key_passphrase=key_passphrase,
                timeout=10,
                cols=80,
                rows=24
            )
            self._open_terminal_tab(srv, session)
            self.config_manager.update_last_connected(server_id)
            show_toast(self, t("toast_session_activated", user=user, host=host), toast_type="success")
            return

        except SSHKeyPassphraseRequiredException as pe:
            dlg = KeyPassphraseDialog(key_path=pe.key_path, parent=self)
            if dlg.exec():
                passphrase = dlg.get_passphrase()
                self.connect_to_server(server_id, key_passphrase=passphrase)
            return

        except SSHAuthRequiredException:
            self._handle_password_fallback(srv, key_passphrase=key_passphrase)

        except Exception as e:
            show_toast(self, t("toast_conn_error", err=str(e)), toast_type="error", duration_ms=5000)

    def _handle_password_fallback(self, srv: Dict[str, Any], key_passphrase: Optional[str] = None) -> None:
        host = srv.get("host", "127.0.0.1")
        port = int(srv.get("port", 22))
        user = srv.get("user", "root")

        pwd_dialog = PasswordPromptDialog(host=host, user=user, port=port, parent=self)
        if not pwd_dialog.exec():
            show_toast(self, t("toast_conn_canceled"), toast_type="warning")
            return

        auth_user, auth_pass = pwd_dialog.get_credentials()

        show_toast(self, t("toast_deploying_key"), toast_type="info", duration_ms=3000)
        QApplication.processEvents()

        try:
            session, success_msg = self.ssh_connector.deploy_key_and_connect(
                host=host,
                port=port,
                user=auth_user,
                password=auth_pass,
                custom_key_path=srv.get("key_path") or None,
                key_passphrase=key_passphrase,
                timeout=10,
                cols=80,
                rows=24
            )
            self._open_terminal_tab(srv, session)
            self.config_manager.update_last_connected(srv.get("id", ""))
            show_toast(self, t("toast_deploy_success"), toast_type="success", duration_ms=6000)

        except Exception as e:
            show_toast(self, t("toast_deploy_error", err=str(e)), toast_type="error", duration_ms=6000)

    def _open_terminal_tab(self, srv: Dict[str, Any], session: SSHSession) -> None:
        tab_name = f">_ {session.user}@{session.host}"
        term_widget = CyberTerminalWidget(session=session, parent=self.tab_widget)
        
        p = get_theme_palette(self.current_theme)
        term_widget.canvas.color_cache = {k: QColor(v) for k, v in p["ansi_colors"].items()}
        
        term_widget.disconnect_requested.connect(lambda: self._on_terminal_disconnected(term_widget))

        tab_idx = self.tab_widget.addTab(term_widget, tab_name)
        self.tab_widget.setCurrentIndex(tab_idx)
        self._update_session_count()

    def _on_close_tab_requested(self, index: int) -> None:
        if index == 0 and self.tab_widget.tabText(0) in (t("dashboard_tab"), "⚡ DASHBOARD"):
            return

        widget = self.tab_widget.widget(index)
        if isinstance(widget, CyberTerminalWidget):
            widget.close()
        self.tab_widget.removeTab(index)
        self._update_session_count()

    def _on_terminal_disconnected(self, term_widget: CyberTerminalWidget) -> None:
        idx = self.tab_widget.indexOf(term_widget)
        if idx >= 0:
            self.tab_widget.setTabText(idx, "[DISCONNECTED]")

    def _update_session_count(self) -> None:
        count = 0
        for i in range(self.tab_widget.count()):
            if isinstance(self.tab_widget.widget(i), CyberTerminalWidget):
                count += 1
        self.lbl_status_sessions.setText(t("sessions_status", count=count))

    # ==================== Snippets & Utilities ====================

    def _on_snippet_triggered(self, cmd_text: str) -> None:
        current_widget = self.tab_widget.currentWidget()
        if isinstance(current_widget, CyberTerminalWidget):
            current_widget.send_command(cmd_text)
            show_toast(self, f"Sent: {cmd_text.strip()}", toast_type="info", duration_ms=1500)
        else:
            show_toast(self, t("err_no_active_session"), toast_type="warning")

    def _open_add_snippet_dialog(self) -> None:
        dialog = AddSnippetDialog(parent=self)
        if dialog.exec():
            name, cmd = dialog.get_data()
            self.config_manager.add_snippet(name, cmd)
            self.snippets_bar.set_snippets(self.config_manager.get_snippets())
            show_toast(self, t("toast_snippet_added", name=name), toast_type="success")

    def _open_key_manager(self) -> None:
        dialog = KeyManagerDialog(key_manager=self.key_manager, parent=self)
        dialog.exec()
