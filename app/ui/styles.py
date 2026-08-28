"""
Futuristic Cyberpunk & Sci-Fi Stylesheet System for CyberSSH.
Supports dynamic on-the-fly theme switching with multiple palettes:
- Cyberpunk Cyan (Default)
- Synthwave Purple
- Matrix Green
"""
from typing import Dict, Any

THEMES = {
    "cyberpunk_cyan": {
        "display_name": "⚡ Cyberpunk Cyan",
        "bg_dark": "#0a0b10",
        "bg_card": "#0f111a",
        "bg_card_hover": "#141724",
        "bg_sidebar": "#0d0e16",
        "bg_header": "#0d0e16",
        "bg_surface": "#161928",
        "bg_hover": "#1f253d",
        "bg_input": "#0c0d14",
        "bg_input_focus": "#10121d",
        "accent_primary": "#00f3ff",
        "accent_primary_text": "#0a0b10",
        "accent_secondary": "#b026ff",
        "accent_success": "#00ff66",
        "accent_warning": "#ffaa00",
        "accent_danger": "#ff0055",
        "text_primary": "#e4ecff",
        "text_secondary": "#8e9cb5",
        "text_muted": "#556075",
        "border_subtle": "#1c2338",
        "border_focus": "#00f3ff",
        "terminal_bg": "#08090e",
        "ansi_colors": {
            "black": "#151824",
            "red": "#ff0055",
            "green": "#00ff66",
            "yellow": "#ffd200",
            "blue": "#00b4ff",
            "magenta": "#b026ff",
            "cyan": "#00f3ff",
            "white": "#d0daf0",
            "bright_black": "#4a5568",
            "bright_red": "#ff3377",
            "bright_green": "#33ff88",
            "bright_yellow": "#ffe033",
            "bright_blue": "#33c4ff",
            "bright_magenta": "#c75cff",
            "bright_cyan": "#4df6ff",
            "bright_white": "#ffffff",
            "default_fg": "#e4ecff",
            "default_bg": "#08090e"
        }
    },
    "synthwave_purple": {
        "display_name": "🔮 Synthwave Purple",
        "bg_dark": "#0d0a14",
        "bg_card": "#130e1d",
        "bg_card_hover": "#1a1328",
        "bg_sidebar": "#100b18",
        "bg_header": "#100b18",
        "bg_surface": "#1c132b",
        "bg_hover": "#281b3d",
        "bg_input": "#0e0917",
        "bg_input_focus": "#150d22",
        "accent_primary": "#b026ff",
        "accent_primary_text": "#ffffff",
        "accent_secondary": "#ff007f",
        "accent_success": "#00f3ff",
        "accent_warning": "#ffb700",
        "accent_danger": "#ff2a6d",
        "text_primary": "#f5e8ff",
        "text_secondary": "#a894c2",
        "text_muted": "#605075",
        "border_subtle": "#251838",
        "border_focus": "#b026ff",
        "terminal_bg": "#09060f",
        "ansi_colors": {
            "black": "#181224",
            "red": "#ff2a6d",
            "green": "#05ffa1",
            "yellow": "#ffe600",
            "blue": "#00f3ff",
            "magenta": "#b026ff",
            "cyan": "#ff007f",
            "white": "#eadef8",
            "bright_black": "#55426e",
            "bright_red": "#ff5588",
            "bright_green": "#4dfec0",
            "bright_yellow": "#fff055",
            "bright_blue": "#5cf6ff",
            "bright_magenta": "#c85dff",
            "bright_cyan": "#ff4da6",
            "bright_white": "#ffffff",
            "default_fg": "#f5e8ff",
            "default_bg": "#09060f"
        }
    },
    "matrix_green": {
        "display_name": "🟢 Matrix Green",
        "bg_dark": "#050c07",
        "bg_card": "#09160d",
        "bg_card_hover": "#0e2014",
        "bg_sidebar": "#07120a",
        "bg_header": "#07120a",
        "bg_surface": "#0e2415",
        "bg_hover": "#14361f",
        "bg_input": "#060e08",
        "bg_input_focus": "#0b1c10",
        "accent_primary": "#00ff66",
        "accent_primary_text": "#0a0b10",
        "accent_secondary": "#00f3ff",
        "accent_success": "#33ff88",
        "accent_warning": "#ffd200",
        "accent_danger": "#ff0055",
        "text_primary": "#d5fcdb",
        "text_secondary": "#75aa80",
        "text_muted": "#46694e",
        "border_subtle": "#122b19",
        "border_focus": "#00ff66",
        "terminal_bg": "#030805",
        "ansi_colors": {
            "black": "#0d1a10",
            "red": "#ff0055",
            "green": "#00ff66",
            "yellow": "#d4ff00",
            "blue": "#00e1ff",
            "magenta": "#38ef7d",
            "cyan": "#00ffaa",
            "white": "#c7f0ce",
            "bright_black": "#3b5c42",
            "bright_red": "#ff4d79",
            "bright_green": "#5cff9d",
            "bright_yellow": "#e3ff4d",
            "bright_blue": "#5df0ff",
            "bright_magenta": "#78ffaa",
            "bright_cyan": "#4dffd0",
            "bright_white": "#ffffff",
            "default_fg": "#d5fcdb",
            "default_bg": "#030805"
        }
    }
}

CYBER_PALETTE = THEMES["cyberpunk_cyan"]
ANSI_COLORS = THEMES["cyberpunk_cyan"]["ansi_colors"]


def get_theme_palette(theme_key: str) -> dict:
    """Returns the palette dictionary for a given theme key."""
    return THEMES.get(theme_key, THEMES["cyberpunk_cyan"])


def get_theme_stylesheet(theme_key: str = "cyberpunk_cyan") -> str:
    """Generates a complete QSS stylesheet customized for the selected theme."""
    p = get_theme_palette(theme_key)

    return f"""
/* Global Window Styling */
QMainWindow, QDialog, QWidget#MainContainer {{
    background-color: {p["bg_dark"]};
    color: {p["text_primary"]};
    font-family: 'Segoe UI', 'Consolas', sans-serif;
    font-size: 13px;
}}

/* All Dialog and Container Labels: High Contrast Fix */
QLabel {{
    color: {p["text_secondary"]};
    font-size: 12px;
}}

QLabel#HeaderTitle {{
    color: {p["accent_primary"]};
    font-weight: 900;
    font-size: 15px;
    letter-spacing: 1px;
}}

/* Sidebar & Header Panels */
QFrame#SidebarFrame {{
    background-color: {p["bg_sidebar"]};
    border-right: 1px solid {p["border_subtle"]};
}}

QFrame#HeaderFrame, QFrame#CustomTitleBar {{
    background-color: {p["bg_header"]};
    border-bottom: 1px solid {p["border_subtle"]};
}}

QFrame#CardFrame {{
    background-color: {p["bg_card"]};
    border: 1px solid {p["border_subtle"]};
    border-radius: 8px;
}}

QFrame#CardFrame:hover {{
    border: 1px solid {p["accent_primary"]};
    background-color: {p["bg_card_hover"]};
}}

/* Push Buttons */
QPushButton {{
    background-color: {p["bg_surface"]};
    color: {p["text_primary"]};
    border: 1px solid {p["border_subtle"]};
    border-radius: 6px;
    padding: 6px 14px;
    font-weight: 600;
    font-size: 12px;
}}

QPushButton:hover {{
    background-color: {p["bg_hover"]};
    border: 1px solid {p["accent_primary"]};
    color: {p["accent_primary"]};
}}

QPushButton:pressed {{
    background-color: {p["accent_primary"]};
    color: {p["accent_primary_text"]};
    border: 1px solid {p["accent_primary"]};
}}

QPushButton:disabled {{
    background-color: {p["bg_dark"]};
    color: {p["text_muted"]};
    border: 1px solid {p["border_subtle"]};
}}

/* Primary Action Buttons (Glowing High-Contrast Accent) */
QPushButton#PrimaryButton, QPushButton#ConnectButton {{
    background-color: {p["accent_primary"]};
    color: {p["accent_primary_text"]};
    border: 1px solid {p["accent_primary"]};
    border-radius: 6px;
    font-weight: 900;
    font-size: 12px;
    letter-spacing: 0.5px;
}}

QPushButton#PrimaryButton:hover, QPushButton#ConnectButton:hover {{
    background-color: #ffffff;
    color: #000000;
    border: 1px solid #ffffff;
}}

QPushButton#PrimaryButton:pressed, QPushButton#ConnectButton:pressed {{
    background-color: {p["bg_surface"]};
    color: {p["accent_primary"]};
    border: 1px solid {p["accent_primary"]};
}}

/* Secondary Purple/Accent Buttons */
QPushButton#PurpleButton {{
    background-color: {p["bg_surface"]};
    color: {p["accent_secondary"]};
    border: 1px solid {p["accent_secondary"]};
    font-weight: bold;
}}

QPushButton#PurpleButton:hover {{
    background-color: {p["accent_secondary"]};
    color: #ffffff;
    border: 1px solid #ffffff;
}}

/* Danger Buttons */
QPushButton#DangerButton {{
    background-color: #2a101b;
    color: {p["accent_danger"]};
    border: 1px solid {p["accent_danger"]};
}}

QPushButton#DangerButton:hover {{
    background-color: {p["accent_danger"]};
    color: #ffffff;
}}

/* Line Edits & Text Inputs */
QLineEdit, QTextEdit, QPlainTextEdit, QSpinBox {{
    background-color: {p["bg_input"]};
    color: {p["text_primary"]};
    border: 1px solid {p["border_subtle"]};
    border-radius: 6px;
    padding: 6px 10px;
    selection-background-color: {p["accent_primary"]};
    selection-color: {p["bg_dark"]};
    font-size: 13px;
}}

QLineEdit:focus, QTextEdit:focus, QPlainTextEdit:focus, QSpinBox:focus {{
    border: 1px solid {p["accent_primary"]};
    background-color: {p["bg_input_focus"]};
}}

QLineEdit:disabled, QTextEdit:disabled {{
    background-color: {p["bg_dark"]};
    color: {p["text_muted"]};
    border: 1px solid {p["border_subtle"]};
}}

/* Combo Boxes */
QComboBox {{
    background-color: {p["bg_input"]};
    color: {p["text_primary"]};
    border: 1px solid {p["border_subtle"]};
    border-radius: 6px;
    padding: 4px 10px;
    font-size: 12px;
    font-weight: 500;
}}

QComboBox:hover, QComboBox:focus {{
    border: 1px solid {p["accent_primary"]};
    color: {p["accent_primary"]};
}}

QComboBox::drop-down {{
    subcontrol-origin: padding;
    subcontrol-position: top right;
    width: 22px;
    border-left: 1px solid {p["border_subtle"]};
}}

QComboBox QAbstractItemView {{
    background-color: {p["bg_card"]};
    color: {p["text_primary"]};
    border: 1px solid {p["accent_primary"]};
    selection-background-color: {p["bg_hover"]};
    selection-color: {p["accent_primary"]};
    outline: none;
    padding: 4px;
}}

/* ScrollBars */
QScrollBar:vertical {{
    border: none;
    background: transparent;
    width: 10px;
    margin: 0px;
}}

QScrollBar::handle:vertical {{
    background: {p["border_subtle"]};
    min-height: 25px;
    border-radius: 5px;
}}

QScrollBar::handle:vertical:hover {{
    background: {p["accent_primary"]};
}}

QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {{
    height: 0px;
}}

QScrollBar:horizontal {{
    border: none;
    background: transparent;
    height: 10px;
    margin: 0px;
}}

QScrollBar::handle:horizontal {{
    background: {p["border_subtle"]};
    min-width: 25px;
    border-radius: 5px;
}}

QScrollBar::handle:horizontal:hover {{
    background: {p["accent_primary"]};
}}

QScrollBar::add-line:horizontal, QScrollBar::sub-line:horizontal {{
    width: 0px;
}}

/* Tab Widgets & Session Tabs */
QTabWidget::pane {{
    border: 1px solid {p["border_subtle"]};
    background-color: {p["terminal_bg"]};
}}

QTabBar::tab {{
    background-color: {p["bg_sidebar"]};
    color: {p["text_secondary"]};
    border: 1px solid {p["border_subtle"]};
    border-bottom: none;
    border-top-left-radius: 6px;
    border-top-right-radius: 6px;
    padding: 8px 18px;
    margin-right: 2px;
    font-weight: 600;
}}

QTabBar::tab:selected {{
    background-color: {p["terminal_bg"]};
    color: {p["accent_primary"]};
    border-top: 2px solid {p["accent_primary"]};
    border-left: 1px solid {p["border_subtle"]};
    border-right: 1px solid {p["border_subtle"]};
}}

QTabBar::tab:hover:!selected {{
    background-color: {p["bg_card"]};
    color: {p["text_primary"]};
}}

/* Status Bar */
QStatusBar {{
    background-color: {p["bg_sidebar"]};
    color: {p["text_secondary"]};
    border-top: 1px solid {p["border_subtle"]};
    font-family: 'Consolas', monospace;
    font-size: 12px;
}}

/* Tooltips */
QToolTip {{
    background-color: {p["bg_card"]};
    color: {p["accent_primary"]};
    border: 1px solid {p["accent_primary"]};
    border-radius: 4px;
    padding: 4px 8px;
    font-size: 12px;
}}

/* Context Menus */
QMenu {{
    background-color: {p["bg_card"]};
    color: {p["text_primary"]};
    border: 1px solid {p["accent_primary"]};
    border-radius: 6px;
    padding: 4px;
}}

QMenu::item {{
    padding: 6px 24px 6px 12px;
    border-radius: 4px;
}}

QMenu::item:selected {{
    background-color: {p["bg_hover"]};
    color: {p["accent_primary"]};
}}

QMenu::separator {{
    height: 1px;
    background-color: {p["border_subtle"]};
    margin: 4px 6px;
}}

/* Transparent Scroll Areas */
QScrollArea,
QScrollArea > QWidget,
QScrollArea > QWidget > QWidget,
QScrollArea #qt_scrollarea_viewport {{
    border: none;
    background-color: transparent !important;
    background: transparent !important;
}}
"""

QSS_STYLESHEET = get_theme_stylesheet("cyberpunk_cyan")
