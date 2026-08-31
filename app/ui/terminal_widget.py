"""
Interactive High-Performance Terminal Emulator Widget for CyberSSH.
Powered by pyte.HistoryScreen + QPainter with custom Cyberpunk ANSI palette,
cursor blinking, mouse selection, keyboard events, and PTY resize synchronization.
"""
import os
import sys
import time
from typing import Optional, Tuple, Dict, Any

import pyte
from PySide6.QtCore import Qt, QTimer, Signal, QRect, QPoint, QSize
from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton,
    QMenu, QApplication, QFrame, QSizePolicy, QToolTip
)
from PySide6.QtGui import (
    QPainter, QColor, QFont, QFontMetricsF, QKeyEvent,
    QMouseEvent, QWheelEvent, QPen, QBrush, QCursor, QClipboard
)

from app.ui.styles import ANSI_COLORS, CYBER_PALETTE
from app.ssh_connector import SSHSession, SSHReaderWorker
from app.i18n import t


class CyberTerminalCanvas(QWidget):
    """Low-level terminal drawing canvas integrating pyte screen buffer."""
    data_to_send = Signal(bytes)
    resized_dims = Signal(int, int)

    def __init__(self, font_family: str = "Consolas", font_size: int = 12, parent: Optional[QWidget] = None):
        super().__init__(parent)
        self.setFocusPolicy(Qt.StrongFocus)
        self.setAttribute(Qt.WA_OpaquePaintEvent, True)
        self.setMouseTracking(True)
        self.setCursor(Qt.IBeamCursor)

        self.font_family = font_family
        self.font_size = font_size
        self.term_font = QFont(self.font_family, self.font_size)
        self.term_font.setStyleHint(QFont.Monospace)
        self.term_font.setFixedPitch(True)

        self._update_font_metrics()

        self.cols = 80
        self.rows = 24

        self.screen = pyte.HistoryScreen(self.cols, self.rows, history=5000)
        self.stream = pyte.ByteStream(self.screen)

        self.cursor_visible = True
        self.cursor_blink_timer = QTimer(self)
        self.cursor_blink_timer.timeout.connect(self._toggle_cursor)
        self.cursor_blink_timer.start(500)

        self.sel_start: Optional[Tuple[int, int]] = None
        self.sel_end: Optional[Tuple[int, int]] = None
        self.is_selecting = False

        self.color_cache: Dict[str, QColor] = {}
        for name, hex_val in ANSI_COLORS.items():
            self.color_cache[name] = QColor(hex_val)

        self.feed_bytes(b"\x1b[1;36m[ CyberSSH Terminal Initialized ]\x1b[0m\r\n")

    def _update_font_metrics(self) -> None:
        self.term_font = QFont(self.font_family, self.font_size)
        self.term_font.setStyleHint(QFont.Monospace)
        self.term_font.setFixedPitch(True)
        metrics = QFontMetricsF(self.term_font)
        self.char_w = max(7.0, metrics.horizontalAdvance("M"))
        self.char_h = max(14.0, metrics.height())
        self.char_ascent = metrics.ascent()

    def set_font_size(self, size: int) -> None:
        self.font_size = max(8, min(28, size))
        self._update_font_metrics()
        self._recompute_dimensions()
        self.update()

    def _toggle_cursor(self) -> None:
        self.cursor_visible = not self.cursor_visible
        self.update()

    def feed_bytes(self, data: bytes) -> None:
        try:
            self.stream.feed(data)
        except Exception:
            try:
                text = data.decode("utf-8", errors="replace")
                self.stream.feed(text.encode("utf-8"))
            except Exception:
                pass
        self.update()

    def resizeEvent(self, event) -> None:
        super().resizeEvent(event)
        self._recompute_dimensions()

    def _recompute_dimensions(self) -> None:
        w = self.width()
        h = self.height()
        new_cols = max(20, int(w / self.char_w))
        new_rows = max(5, int(h / self.char_h))

        if new_cols != self.cols or new_rows != self.rows:
            self.cols = new_cols
            self.rows = new_rows
            try:
                self.screen.resize(lines=self.rows, columns=self.cols)
            except Exception:
                pass
            self.resized_dims.emit(self.cols, self.rows)
            self.update()

    def _resolve_color(self, color_spec: Any, is_bg: bool = False) -> QColor:
        if not color_spec or color_spec == "default":
            return self.color_cache.get("default_bg" if is_bg else "default_fg", QColor("#08090e" if is_bg else "#e4ecff"))

        if isinstance(color_spec, str):
            if color_spec in self.color_cache:
                return self.color_cache[color_spec]
            if len(color_spec) == 6:
                try:
                    return QColor(f"#{color_spec}")
                except Exception:
                    pass

        return self.color_cache.get("default_bg" if is_bg else "default_fg", QColor("#08090e" if is_bg else "#e4ecff"))

    def paintEvent(self, event) -> None:
        painter = QPainter(self)
        painter.setFont(self.term_font)

        bg_color = self.color_cache.get("default_bg", QColor("#08090e"))
        painter.fillRect(self.rect(), bg_color)

        cursor_x = self.screen.cursor.x
        cursor_y = self.screen.cursor.y
        cursor_hidden = self.screen.cursor.hidden

        buffer = self.screen.buffer
        num_rows = min(self.rows, len(buffer))

        sel_min, sel_max = None, None
        if self.sel_start and self.sel_end:
            s_col, s_row = self.sel_start
            e_col, e_row = self.sel_end
            if (s_row, s_col) > (e_row, e_col):
                sel_min = (e_row, e_col)
                sel_max = (s_row, s_col)
            else:
                sel_min = (s_row, s_col)
                sel_max = (e_row, e_col)

        for row_idx in range(num_rows):
            line = buffer[row_idx]
            y_top = row_idx * self.char_h
            y_text = y_top + self.char_ascent

            for col_idx in range(min(self.cols, len(line))):
                char_obj = line[col_idx]
                char_str = char_obj.data or " "
                x_left = col_idx * self.char_w

                fg = self._resolve_color(char_obj.fg, is_bg=False)
                bg = self._resolve_color(char_obj.bg, is_bg=True)

                if char_obj.reverse:
                    fg, bg = bg, fg

                is_selected = False
                if sel_min and sel_max:
                    pos = (row_idx, col_idx)
                    if sel_min <= pos <= sel_max:
                        is_selected = True

                cell_rect = QRect(int(x_left), int(y_top), int(self.char_w + 1), int(self.char_h + 1))
                if is_selected:
                    painter.fillRect(cell_rect, QColor(0, 243, 255, 90))
                    fg = QColor("#ffffff")
                elif bg != bg_color:
                    painter.fillRect(cell_rect, bg)

                if char_str != " ":
                    painter.setPen(fg)
                    painter.drawText(QPoint(int(x_left), int(y_text)), char_str)

        if not cursor_hidden and self.cursor_visible and self.hasFocus():
            # Fix #20: use round() instead of int() to avoid accumulated rounding drift
            c_x = round(cursor_x * self.char_w)
            c_y = round(cursor_y * self.char_h)
            cursor_rect = QRect(c_x, c_y, round(self.char_w), round(self.char_h))
            painter.fillRect(cursor_rect, QColor(0, 243, 255, 180))

        painter.end()

    # ==================== Keyboard Input ====================

    def keyPressEvent(self, event: QKeyEvent) -> None:
        key = event.key()
        modifiers = event.modifiers()
        text = event.text()

        if modifiers == (Qt.ControlModifier | Qt.ShiftModifier) and key == Qt.Key_C:
            self.copy_selection()
            return
        if modifiers == (Qt.ControlModifier | Qt.ShiftModifier) and key == Qt.Key_V:
            self.paste_clipboard()
            return
        if modifiers == Qt.ControlModifier and key == Qt.Key_Insert:
            self.copy_selection()
            return
        if modifiers == Qt.ShiftModifier and key == Qt.Key_Insert:
            self.paste_clipboard()
            return

        key_map = {
            Qt.Key_Return: b"\r",
            Qt.Key_Enter: b"\r",
            Qt.Key_Backspace: b"\x7f",
            Qt.Key_Tab: b"\t",
            Qt.Key_Escape: b"\x1b",
            Qt.Key_Up: b"\x1b[A",
            Qt.Key_Down: b"\x1b[B",
            Qt.Key_Right: b"\x1b[C",
            Qt.Key_Left: b"\x1b[D",
            Qt.Key_Home: b"\x1b[H",
            Qt.Key_End: b"\x1b[F",
            Qt.Key_PageUp: b"\x1b[5~",
            Qt.Key_PageDown: b"\x1b[6~",
            Qt.Key_Insert: b"\x1b[2~",
            Qt.Key_Delete: b"\x1b[3~",
            Qt.Key_F1: b"\x1bOP",
            Qt.Key_F2: b"\x1bOQ",
            Qt.Key_F3: b"\x1bOR",
            Qt.Key_F4: b"\x1bOS",
            Qt.Key_F5: b"\x1b[15~",
            Qt.Key_F6: b"\x1b[16~",
            Qt.Key_F7: b"\x1b[17~",
            Qt.Key_F8: b"\x1b[18~",
            Qt.Key_F9: b"\x1b[19~",
            Qt.Key_F10: b"\x1b[20~",
            Qt.Key_F11: b"\x1b[21~",
            Qt.Key_F12: b"\x1b[22~"
        }

        if modifiers == Qt.ControlModifier:
            if Qt.Key_A <= key <= Qt.Key_Z:
                ctrl_byte = bytes([key - Qt.Key_A + 1])
                self.data_to_send.emit(ctrl_byte)
                return
            elif key == Qt.Key_BracketLeft:
                self.data_to_send.emit(b"\x1b")
                return
            elif key == Qt.Key_Backslash:
                self.data_to_send.emit(b"\x1c")
                return

        if key in key_map:
            self.data_to_send.emit(key_map[key])
            return

        if text:
            self.data_to_send.emit(text.encode("utf-8"))

    # ==================== Mouse Wheel Scroll (fix #14+#15) ====================

    def wheelEvent(self, event: QWheelEvent) -> None:
        """Scrolls through pyte HistoryScreen history on mouse wheel."""
        delta = event.angleDelta().y()
        if delta == 0:
            return
        # Positive delta = scroll up (show older history); negative = scroll down (back to present)
        lines_to_scroll = max(1, abs(delta) // 40)
        try:
            if delta > 0:
                # Scroll toward history (older output)
                for _ in range(lines_to_scroll):
                    if self.screen.history.top:
                        self.screen.prev_page()
            else:
                # Scroll back to present
                for _ in range(lines_to_scroll):
                    if self.screen.history.bottom:
                        self.screen.next_page()
        except Exception:
            pass
        self.update()

    # ==================== Mouse & Selection ====================

    def mousePressEvent(self, event: QMouseEvent) -> None:
        if event.button() == Qt.LeftButton:
            col = int(event.position().x() / self.char_w)
            row = int(event.position().y() / self.char_h)
            self.sel_start = (col, row)
            self.sel_end = (col, row)
            self.is_selecting = True
            self.update()
        elif event.button() == Qt.RightButton:
            self._show_context_menu(event.globalPosition().toPoint())

    def mouseMoveEvent(self, event: QMouseEvent) -> None:
        if self.is_selecting:
            col = int(event.position().x() / self.char_w)
            row = int(event.position().y() / self.char_h)
            self.sel_end = (col, row)
            self.update()

    def mouseReleaseEvent(self, event: QMouseEvent) -> None:
        if event.button() == Qt.LeftButton:
            self.is_selecting = False
            if self.sel_start == self.sel_end:
                self.sel_start = None
                self.sel_end = None
            self.update()

    def mouseDoubleClickEvent(self, event: QMouseEvent) -> None:
        col = int(event.position().x() / self.char_w)
        row = int(event.position().y() / self.char_h)
        if 0 <= row < len(self.screen.buffer):
            line = self.screen.buffer[row]
            left = col
            while left > 0 and line[left - 1].data and not line[left - 1].data.isspace():
                left -= 1
            right = col
            while right < len(line) - 1 and line[right + 1].data and not line[right + 1].data.isspace():
                right += 1
            self.sel_start = (left, row)
            self.sel_end = (right, row)
            self.update()

    def get_selected_text(self) -> str:
        if not self.sel_start or not self.sel_end:
            return ""

        s_col, s_row = self.sel_start
        e_col, e_row = self.sel_end
        if (s_row, s_col) > (e_row, e_col):
            s_row, s_col, e_row, e_col = e_row, e_col, s_row, s_col

        lines_text = []
        buffer = self.screen.buffer

        for r in range(s_row, min(e_row + 1, len(buffer))):
            line = buffer[r]
            c_start = s_col if r == s_row else 0
            c_end = e_col if r == e_row else len(line) - 1
            row_str = "".join([line[c].data or " " for c in range(c_start, min(c_end + 1, len(line)))])
            lines_text.append(row_str.rstrip())

        return "\n".join(lines_text)

    def copy_selection(self) -> None:
        text = self.get_selected_text()
        if text:
            clipboard = QApplication.clipboard()
            clipboard.setText(text)

    def paste_clipboard(self) -> None:
        clipboard = QApplication.clipboard()
        text = clipboard.text()
        if text:
            self.data_to_send.emit(text.encode("utf-8"))

    def select_all(self) -> None:
        self.sel_start = (0, 0)
        self.sel_end = (self.cols - 1, self.rows - 1)
        self.update()

    def clear_screen(self) -> None:
        self.screen.reset()
        self.update()

    def _show_context_menu(self, pos: QPoint) -> None:
        menu = QMenu(self)
        act_copy = menu.addAction(t("ctx_copy"))
        act_copy.triggered.connect(self.copy_selection)
        if not self.get_selected_text():
            act_copy.setEnabled(False)

        act_paste = menu.addAction(t("ctx_paste"))
        act_paste.triggered.connect(self.paste_clipboard)

        menu.addSeparator()
        act_sel_all = menu.addAction(t("ctx_select_all"))
        act_sel_all.triggered.connect(self.select_all)

        act_clear = menu.addAction(t("ctx_clear"))
        act_clear.triggered.connect(self.clear_screen)

        menu.exec(pos)


class CyberTerminalWidget(QWidget):
    """Complete Terminal container with Toolbar and PTY controller."""
    session_closed = Signal(str)
    disconnect_requested = Signal()

    def __init__(self, session: Optional[SSHSession] = None, parent: Optional[QWidget] = None):
        super().__init__(parent)
        self.session = session
        self.reader_worker: Optional[SSHReaderWorker] = None

        self._setup_ui()
        if session:
            self.attach_session(session)

    def _setup_ui(self) -> None:
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)

        # Top Mini Session Header Bar
        self.header_bar = QFrame()
        self.header_bar.setFixedHeight(34)
        self.header_bar.setStyleSheet("""
            QFrame {
                background-color: #0d0e16;
                border-bottom: 1px solid #1c2338;
            }
        """)
        h_layout = QHBoxLayout(self.header_bar)
        h_layout.setContentsMargins(10, 2, 10, 2)
        h_layout.setSpacing(8)

        self.lbl_target = QLabel("SSH SESSION: DISCONNECTED")
        self.lbl_target.setStyleSheet("color: #00f3ff; font-weight: bold; font-family: 'Consolas', monospace; font-size: 12px;")
        h_layout.addWidget(self.lbl_target)

        self.lbl_dims = QLabel("[80x24]")
        self.lbl_dims.setStyleSheet("color: #8e9cb5; font-family: 'Consolas', monospace; font-size: 11px;")
        h_layout.addWidget(self.lbl_dims)

        h_layout.addStretch()

        # Font Zoom Buttons
        btn_zoom_out = QPushButton("A-")
        btn_zoom_out.setFixedSize(26, 22)
        btn_zoom_out.setToolTip("Decrease Font Size")
        btn_zoom_out.clicked.connect(lambda: self.canvas.set_font_size(self.canvas.font_size - 1))
        h_layout.addWidget(btn_zoom_out)

        btn_zoom_in = QPushButton("A+")
        btn_zoom_in.setFixedSize(26, 22)
        btn_zoom_in.setToolTip("Increase Font Size")
        btn_zoom_in.clicked.connect(lambda: self.canvas.set_font_size(self.canvas.font_size + 1))
        h_layout.addWidget(btn_zoom_in)

        # Clear button
        self.btn_clear = QPushButton(t("btn_clear"))
        self.btn_clear.setFixedHeight(22)
        self.btn_clear.clicked.connect(lambda: self.canvas.clear_screen())
        h_layout.addWidget(self.btn_clear)

        # Disconnect button
        self.btn_disc = QPushButton(t("btn_disconnect"))
        self.btn_disc.setObjectName("DangerButton")
        self.btn_disc.setFixedHeight(22)
        self.btn_disc.clicked.connect(self._on_disconnect_clicked)
        h_layout.addWidget(self.btn_disc)

        layout.addWidget(self.header_bar)

        # Terminal Drawing Canvas
        self.canvas = CyberTerminalCanvas(parent=self)
        self.canvas.data_to_send.connect(self._send_to_session)
        self.canvas.resized_dims.connect(self._on_canvas_resized)
        layout.addWidget(self.canvas, 1)

    def retranslate_ui(self) -> None:
        self.btn_clear.setText(t("btn_clear"))
        self.btn_disc.setText(t("btn_disconnect"))

    def attach_session(self, session: SSHSession) -> None:
        self.session = session
        self.lbl_target.setText(f"● {session.user}@{session.host}:{session.port}")
        self.lbl_target.setStyleSheet("color: #00ff66; font-weight: bold; font-family: 'Consolas', monospace; font-size: 12px;")

        self.reader_worker = SSHReaderWorker(session)
        self.reader_worker.data_received.connect(self.canvas.feed_bytes)
        self.reader_worker.session_closed.connect(self._on_session_closed)
        self.reader_worker.start()

        self.session.resize(self.canvas.cols, self.canvas.rows)
        self.canvas.setFocus()

    def send_command(self, cmd_text: str) -> None:
        if not cmd_text.endswith("\n"):
            cmd_text += "\n"
        self._send_to_session(cmd_text.encode("utf-8"))

    def _send_to_session(self, data: bytes) -> None:
        if self.session and self.session.is_running:
            self.session.send(data)

    def _on_canvas_resized(self, cols: int, rows: int) -> None:
        self.lbl_dims.setText(f"[{cols}x{rows}]")
        if self.session and self.session.is_running:
            self.session.resize(cols, rows)

    def _on_session_closed(self, msg: str) -> None:
        self.lbl_target.setText("● DISCONNECTED")
        self.lbl_target.setStyleSheet("color: #ff0055; font-weight: bold; font-family: 'Consolas', monospace; font-size: 12px;")
        self.canvas.feed_bytes(f"\r\n\x1b[1;31m[ {msg} ]\x1b[0m\r\n".encode("utf-8"))
        self.session_closed.emit(msg)

    def _on_disconnect_clicked(self) -> None:
        if self.session:
            self.session.close()
        if self.reader_worker:
            self.reader_worker.stop()
        self.disconnect_requested.emit()

    def close(self) -> bool:
        if self.session:
            self.session.close()
        if self.reader_worker:
            self.reader_worker.stop()
        return super().close()
