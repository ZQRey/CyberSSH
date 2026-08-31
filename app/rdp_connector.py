"""
RDP Connector utilities for CyberSSH.
Handles launch of external mstsc.exe with dynamically generated .rdp files,
credential management, and RDP disconnection reason code translation.
"""
import os
import tempfile
import subprocess
from typing import Dict, Any, Optional

from app.i18n import t


RDP_DISCONNECT_REASONS = {
    1: "Local user requested disconnection.",
    2: "Remote session was terminated by user.",
    3: "Remote session was terminated by administrator.",
    260: "DNS lookup failed or remote host is unreachable.",
    262: "Network connection was broken.",
    264: "Access denied or concurrent connection limit reached.",
    516: "Remote Desktop connection was closed unexpectedly.",
    518: "Host key or server certificate negotiation failed.",
    3334: "Protocol error during session handshake."
}


def get_disconnect_reason_text(code: int) -> str:
    """Returns human-readable explanation of an RDP disconnect code."""
    return RDP_DISCONNECT_REASONS.get(code, f"Unknown disconnect reason code: {code}")


class RDPConnector:
    """Manages external RDP connections via Windows mstsc.exe."""

    @staticmethod
    def launch_external_mstsc(
        host: str,
        port: int = 3389,
        user: str = "",
        domain: str = "",
        smart_sizing: bool = True,
        fullscreen: bool = False
    ) -> subprocess.Popen:
        """
        Creates a temporary .rdp file and launches mstsc.exe asynchronously.
        """
        full_address = f"{host}:{port}" if port != 3389 else host
        full_user = f"{domain}\\{user}" if domain and user else user

        rdp_content = [
            f"full address:s:{full_address}",
            f"username:s:{full_user}",
            "prompt for credentials:i:1",
            "redirectclipboard:i:1",
            "redirectprinters:i:0",
            "redirectcomports:i:0",
            "redirectsmartcards:i:0",
            f"smart sizing:i:{1 if smart_sizing else 0}",
            f"screen mode id:i:{2 if fullscreen else 1}",
            "desktopwidth:i:1280",
            "desktopheight:i:800",
            "session bpp:i:32",
            "compression:i:1",
            "keyboardhook:i:2",
            "audiomode:i:0",
            "authentication level:i:2"
        ]

        temp_dir = tempfile.gettempdir()
        rdp_filename = os.path.join(temp_dir, f"cyberssh_rdp_{host}_{port}.rdp")
        with open(rdp_filename, "w", encoding="utf-8") as f:
            f.write("\r\n".join(rdp_content) + "\r\n")

        # Launch mstsc with .rdp file
        proc = subprocess.Popen(["mstsc.exe", rdp_filename])
        return proc
