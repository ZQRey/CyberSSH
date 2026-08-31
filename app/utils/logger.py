"""
Centralized logging system for CyberSSH.
Writes log entries with rotation to %APPDATA%\\CyberSSH\\cyberssh.log and prints to stdout.
"""
import os
import logging
from logging.handlers import RotatingFileHandler
from typing import Optional
from app.utils.helpers import get_appdata_dir

from PySide6.QtCore import QObject, Signal

_LOGGER_INITIALIZED = False
_LOG_FILE_PATH: Optional[str] = None


class QLogEmitter(QObject):
    """Qt signal emitter for streaming log records into the UI safely across threads."""
    log_record = Signal(str, str)  # (levelname, formatted_msg)


log_emitter = QLogEmitter()


class QtLogHandler(logging.Handler):
    """Logging handler that forwards records to Qt signals."""

    def __init__(self, emitter: QLogEmitter):
        super().__init__()
        self.emitter = emitter

    def emit(self, record: logging.LogRecord) -> None:
        try:
            msg = self.format(record)
            self.emitter.log_record.emit(record.levelname, msg)
        except Exception:
            self.handleError(record)


def get_log_file_path() -> str:
    """Returns the absolute path to the log file."""
    global _LOG_FILE_PATH
    if not _LOG_FILE_PATH:
        appdata = get_appdata_dir()
        _LOG_FILE_PATH = os.path.join(appdata, "cyberssh.log")
    return _LOG_FILE_PATH


def setup_logger() -> logging.Logger:
    """Initializes and returns the CyberSSH logger."""
    global _LOGGER_INITIALIZED
    logger = logging.getLogger("CyberSSH")

    if not _LOGGER_INITIALIZED:
        logger.setLevel(logging.DEBUG)
        log_file = get_log_file_path()

        formatter = logging.Formatter(
            "[%(asctime)s] [%(levelname)s] %(message)s",
            datefmt="%Y-%m-%d %H:%M:%S"
        )

        # Rotating file handler (5 MB max, 3 backups)
        try:
            file_handler = RotatingFileHandler(
                log_file,
                maxBytes=5 * 1024 * 1024,
                backupCount=3,
                encoding="utf-8"
            )
            file_handler.setLevel(logging.DEBUG)
            file_handler.setFormatter(formatter)
            logger.addHandler(file_handler)
        except Exception as e:
            print(f"[Logger] Failed to create file handler: {e}")

        # Console handler
        console_handler = logging.StreamHandler()
        console_handler.setLevel(logging.INFO)
        console_handler.setFormatter(formatter)
        logger.addHandler(console_handler)

        # Qt Signal handler for live UI stream
        qt_handler = QtLogHandler(log_emitter)
        qt_handler.setLevel(logging.DEBUG)
        qt_handler.setFormatter(formatter)
        logger.addHandler(qt_handler)

        _LOGGER_INITIALIZED = True

    return logger


_logger = setup_logger()



def log_info(message: str) -> None:
    _logger.info(message)


def log_warning(message: str) -> None:
    _logger.warning(message)


def log_error(message: str) -> None:
    _logger.error(message)


def log_debug(message: str) -> None:
    _logger.debug(message)


def get_log_contents() -> str:
    """Reads and returns the current log file contents."""
    log_path = get_log_file_path()
    if os.path.exists(log_path):
        try:
            with open(log_path, "r", encoding="utf-8", errors="replace") as f:
                return f.read()
        except Exception as e:
            return f"Error reading log file: {e}"
    return "Log file is empty."


def clear_log_file() -> bool:
    """Clears the log file."""
    log_path = get_log_file_path()
    try:
        with open(log_path, "w", encoding="utf-8") as f:
            f.write("")
        log_info("Log file cleared by user.")
        return True
    except Exception as e:
        log_error(f"Failed to clear log file: {e}")
        return False
