"""
Helper functions for CyberSSH.
"""
import os
import socket
import time
from typing import Tuple, Optional


def get_appdata_dir() -> str:
    r"""Returns the CyberSSH AppData directory (%APPDATA%\CyberSSH)."""
    appdata = os.environ.get("APPDATA")
    if not appdata:
        appdata = os.path.expanduser("~")
    target_dir = os.path.join(appdata, "CyberSSH")
    os.makedirs(target_dir, exist_ok=True)
    return target_dir


def get_ssh_dir() -> str:
    r"""Returns the default user .ssh directory (%USERPROFILE%\.ssh)."""
    home = os.path.expanduser("~")
    ssh_dir = os.path.join(home, ".ssh")
    os.makedirs(ssh_dir, exist_ok=True)
    return ssh_dir


def check_tcp_port(host: str, port: int, timeout: float = 2.0) -> Tuple[bool, Optional[float]]:
    """
    Checks if a TCP port is open and measures latency in milliseconds.
    Returns (is_open, latency_ms).
    """
    start = time.perf_counter()
    try:
        sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        sock.settimeout(timeout)
        result = sock.connect_ex((host, port))
        sock.close()
        elapsed_ms = (time.perf_counter() - start) * 1000.0
        if result == 0:
            return True, round(elapsed_ms, 1)
        else:
            return False, None
    except Exception:
        return False, None


def format_bytes(num_bytes: int) -> str:
    """Formats byte count into human readable string."""
    for unit in ["B", "KB", "MB", "GB", "TB"]:
        if abs(num_bytes) < 1024.0:
            return f"{num_bytes:3.1f} {unit}"
        num_bytes /= 1024.0
    return f"{num_bytes:.1f} PB"
