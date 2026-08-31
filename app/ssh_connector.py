"""
SSH Connector for CyberSSH.
Handles Paramiko SSH connection, encrypted key unlocking, key-first authentication,
automated key deployment fallback, interactive PTY sessions, and asynchronous streaming.

Fixes applied:
  #1  - SSHConnectionWorker / SSHDeployWorker: SSH operations run in QThread, never blocks GUI.
  #4  - deploy_key_and_connect uses SFTP instead of shell echo to avoid injection.
  #7  - SSHReaderWorker.stop() no longer calls wait() from GUI thread.
  #11 - CyberHostKeyPolicy replaces AutoAddPolicy; raises SSHUnknownHostException for new hosts.
  #16 - Removed hardcoded Russian success message; caller receives i18n key instead.
  #32 - Removed redundant `password = passphrase if passphrase else None` line.
"""
import os
import time
import base64
import hashlib
import socket
import threading
from typing import Optional, Tuple, Callable, Set

import paramiko
from PySide6.QtCore import QObject, Signal, QThread

from app.ssh_key_manager import SSHKeyManager


# ---------------------------------------------------------------------------
# Custom Exceptions
# ---------------------------------------------------------------------------

class SSHAuthRequiredException(Exception):
    """Raised when key-based authentication fails and user password is required."""
    def __init__(self, message: str = "SSH Key rejected by remote server. Password required for key installation."):
        super().__init__(message)


class SSHKeyPassphraseRequiredException(Exception):
    """Raised when the private key is encrypted and requires a passphrase to unlock."""
    def __init__(self, key_path: str):
        self.key_path = key_path
        super().__init__(f"Private key {key_path} requires a passphrase.")


class SSHUnknownHostException(Exception):
    """Raised when the remote host key is not in the trusted set (fix #11)."""
    def __init__(self, hostname: str, key_type: str, fingerprint: str):
        self.hostname = hostname
        self.key_type = key_type
        self.fingerprint = fingerprint
        super().__init__(f"Unknown host key for {hostname}: {fingerprint}")


# ---------------------------------------------------------------------------
# Host Key Policy (fix #11: replaces AutoAddPolicy)
# ---------------------------------------------------------------------------

class CyberHostKeyPolicy(paramiko.MissingHostKeyPolicy):
    """
    Custom host-key policy that accepts only fingerprints present in the
    ``trusted_fingerprints`` set; raises SSHUnknownHostException for all others.
    This replaces the insecure ``AutoAddPolicy`` which blindly accepts any key.
    """

    def __init__(self, trusted_fingerprints: Set[str]):
        self._trusted = trusted_fingerprints

    @staticmethod
    def _fingerprint(key: paramiko.PKey) -> str:
        digest = hashlib.sha256(key.asbytes()).digest()
        return "SHA256:" + base64.b64encode(digest).decode().rstrip("=")

    def missing_host_key(self, client, hostname: str, key: paramiko.PKey) -> None:
        fp = self._fingerprint(key)
        if fp in self._trusted:
            return  # Trusted – proceed silently
        raise SSHUnknownHostException(hostname, key.get_name(), fp)


# ---------------------------------------------------------------------------
# SSH Session
# ---------------------------------------------------------------------------

class SSHSession:
    """Represents an active interactive SSH PTY channel session."""

    def __init__(self, client: paramiko.SSHClient, channel: paramiko.Channel, host: str, user: str, port: int):
        self.client = client
        self.channel = channel
        self.host = host
        self.user = user
        self.port = port
        self.is_running = True
        self.start_time = time.time()

    def send(self, data: bytes) -> None:
        """Sends raw bytes to the remote shell."""
        if self.channel and not self.channel.closed:
            try:
                self.channel.send(data)
            except Exception as e:
                print(f"[SSHSession] Error sending data: {e}")

    def resize(self, cols: int, rows: int) -> None:
        """Resizes the remote PTY window."""
        if self.channel and not self.channel.closed:
            try:
                self.channel.resize_pty(width=cols, height=rows)
            except Exception as e:
                print(f"[SSHSession] Error resizing PTY: {e}")

    def close(self) -> None:
        """Closes channel and SSH client."""
        self.is_running = False
        try:
            if self.channel:
                self.channel.close()
        except Exception:
            pass
        try:
            if self.client:
                self.client.close()
        except Exception:
            pass


# ---------------------------------------------------------------------------
# SSH Reader Worker (background stream reader)
# ---------------------------------------------------------------------------

class SSHReaderWorker(QThread):
    """Background worker thread that reads raw bytes from SSH channel and emits Qt signals."""
    data_received = Signal(bytes)
    session_closed = Signal(str)
    error_occurred = Signal(str)

    def __init__(self, session: SSHSession):
        super().__init__()
        self.session = session
        self._stop_requested = False

    def run(self) -> None:
        channel = self.session.channel
        channel.settimeout(0.1)

        while not self._stop_requested and self.session.is_running:
            if channel.closed:
                break
            try:
                if channel.recv_ready():
                    data = channel.recv(8192)
                    if not data:
                        break
                    self.data_received.emit(data)
                elif channel.exit_status_ready():
                    break
                else:
                    self.msleep(10)
            except socket.timeout:
                continue
            except (ConnectionResetError, ConnectionAbortedError, EOFError):
                break
            except Exception as e:
                if not self._stop_requested:
                    self.error_occurred.emit(str(e))
                break

        self.session_closed.emit(f"Connection to {self.session.user}@{self.session.host}:{self.session.port} closed.")

    def stop(self) -> None:
        """Fix #7: signal the thread to stop without blocking the calling thread."""
        self._stop_requested = True
        self.quit()  # Ask the thread's event loop to exit (non-blocking)
        # Do NOT call self.wait() here — it would block the GUI thread.
        # The thread will finish on its own within one 100ms timeout cycle.


# ---------------------------------------------------------------------------
# SSH Connector (low-level connection logic)
# ---------------------------------------------------------------------------

class SSHConnector:
    """Manages SSH connections with automatic key deployment and passphrase fallback."""

    def __init__(self, key_manager: Optional[SSHKeyManager] = None):
        self.key_manager = key_manager or SSHKeyManager()

    def load_private_key(self, key_path: str, passphrase: Optional[str] = None) -> Optional[paramiko.PKey]:
        """Attempts to load private key with optional passphrase.
        Fix #32: removed redundant `password = passphrase if passphrase else None`.
        """
        if not key_path or not os.path.exists(key_path):
            return None

        # DSSKey was removed in paramiko 3.x — only try classes that exist
        for key_cls in (paramiko.Ed25519Key, paramiko.RSAKey, paramiko.ECDSAKey):
            try:
                return key_cls.from_private_key_file(key_path, password=passphrase)
            except paramiko.PasswordRequiredException:
                raise SSHKeyPassphraseRequiredException(key_path)
            except Exception:
                continue

        try:
            return paramiko.PKey.from_private_key_file(key_path, password=passphrase)
        except paramiko.PasswordRequiredException:
            raise SSHKeyPassphraseRequiredException(key_path)
        except Exception:
            return None

    def connect(
        self,
        host: str,
        port: int = 22,
        user: str = "root",
        custom_key_path: Optional[str] = None,
        key_passphrase: Optional[str] = None,
        timeout: int = 10,
        cols: int = 80,
        rows: int = 24,
        trusted_fingerprints: Optional[Set[str]] = None
    ) -> SSHSession:
        """
        Attempts to connect via SSH using the local public/private key.
        Fix #11: Uses CyberHostKeyPolicy instead of the insecure AutoAddPolicy.
        Raises SSHUnknownHostException for new/untrusted host keys.
        """
        key_path = custom_key_path or self.key_manager.get_preferred_key_path()

        client = paramiko.SSHClient()
        # Fix #11: use our safe policy; raises SSHUnknownHostException for unknown keys
        client.set_missing_host_key_policy(CyberHostKeyPolicy(trusted_fingerprints or set()))

        pkey = self.load_private_key(key_path, passphrase=key_passphrase)

        try:
            if pkey:
                client.connect(
                    hostname=host,
                    port=port,
                    username=user,
                    pkey=pkey,
                    timeout=timeout,
                    banner_timeout=timeout,
                    auth_timeout=timeout,
                    look_for_keys=False,
                    allow_agent=False
                )
            else:
                client.connect(
                    hostname=host,
                    port=port,
                    username=user,
                    key_filename=key_path if key_path and os.path.exists(key_path) else None,
                    timeout=timeout,
                    banner_timeout=timeout,
                    auth_timeout=timeout,
                    look_for_keys=True,
                    allow_agent=True
                )
        except paramiko.AuthenticationException:
            client.close()
            raise SSHAuthRequiredException(
                f"SSH Key authentication failed for {user}@{host}:{port}. Password required to install public key."
            )
        except SSHUnknownHostException:
            client.close()
            raise  # Re-raise so the worker / caller can handle UI flow
        except Exception as e:
            client.close()
            raise e

        # Open interactive shell PTY.
        # Set UTF-8 locale explicitly so TUI apps (btop, htop, vim, etc.) work correctly.
        # Many SSH servers on Linux/BSD don't forward the client locale automatically,
        # so without this, btop prints "ERROR: No UTF-8 locale detected!".
        # Note: some servers have AcceptEnv disabled in sshd_config — the environment
        # dict is sent via SSH_MSG_CHANNEL_REQUEST "env" packets which are server-side
        # optional, but most modern sshd accept LANG and LC_*.
        utf8_env = {
            "LANG": "en_US.UTF-8",
            "LC_ALL": "en_US.UTF-8",
            "TERM": "xterm-256color",
        }
        channel = client.invoke_shell(
            term="xterm-256color",
            width=cols,
            height=rows,
            environment=utf8_env
        )
        return SSHSession(client=client, channel=channel, host=host, user=user, port=port)

    def deploy_key_and_connect(
        self,
        host: str,
        port: int = 22,
        user: str = "root",
        password: str = "",
        custom_key_path: Optional[str] = None,
        key_passphrase: Optional[str] = None,
        timeout: int = 10,
        cols: int = 80,
        rows: int = 24,
        on_progress: Optional[Callable[[str], None]] = None,
        trusted_fingerprints: Optional[Set[str]] = None
    ) -> Tuple[SSHSession, str]:
        """
        1. Connects with password.
        2. Fix #4: Uploads local public key via SFTP (no shell injection risk).
        3. Disconnects password session.
        4. Reconnects using newly deployed SSH key.
        5. Fix #16: Returns i18n-neutral success marker instead of hardcoded Russian text.
        """
        if on_progress:
            on_progress("Authenticating with password...")

        key_info = self.key_manager.ensure_keypair()
        pub_key_content = key_info.public_key_content.strip()

        # Step 1: Connect with password
        client = paramiko.SSHClient()
        client.set_missing_host_key_policy(CyberHostKeyPolicy(trusted_fingerprints or set()))

        try:
            client.connect(
                hostname=host,
                port=port,
                username=user,
                password=password,
                timeout=timeout,
                banner_timeout=timeout,
                auth_timeout=timeout,
                look_for_keys=False,
                allow_agent=False
            )
        except SSHUnknownHostException:
            client.close()
            raise
        except Exception as e:
            client.close()
            raise Exception(f"Password authentication failed: {e}")

        if on_progress:
            on_progress("Configuring ~/.ssh/authorized_keys on remote server...")

        # Fix #4: Use SFTP instead of shell echo to safely write the key (no injection risk)
        try:
            sftp = client.open_sftp()
            try:
                # Ensure ~/.ssh directory exists with correct permissions
                try:
                    sftp.mkdir(".ssh")
                except IOError:
                    pass  # Already exists
                sftp.chmod(".ssh", 0o700)

                # Read existing authorized_keys (if any) and append our key if not present
                authorized_keys_path = ".ssh/authorized_keys"
                try:
                    with sftp.file(authorized_keys_path, "r") as f:
                        existing_content = f.read().decode("utf-8", errors="replace")
                except IOError:
                    existing_content = ""

                if pub_key_content not in existing_content:
                    new_content = existing_content.rstrip("\n") + "\n" + pub_key_content + "\n"
                    with sftp.file(authorized_keys_path, "w") as f:
                        f.write(new_content.encode("utf-8"))

                sftp.chmod(authorized_keys_path, 0o600)
            finally:
                sftp.close()
        except Exception as e:
            client.close()
            raise Exception(f"Failed to install public key via SFTP: {e}")

        client.close()

        if on_progress:
            on_progress("SSH key successfully uploaded! Initializing key-based session...")

        # Step 3: Connect using the newly deployed key
        session = self.connect(
            host=host,
            port=port,
            user=user,
            custom_key_path=custom_key_path or key_info.private_path,
            key_passphrase=key_passphrase,
            timeout=timeout,
            cols=cols,
            rows=rows,
            trusted_fingerprints=trusted_fingerprints
        )

        # Fix #16: return i18n key instead of hardcoded Russian string
        return session, "toast_ssh_deploy_success"


# ---------------------------------------------------------------------------
# Async Workers for GUI (fix #1: SSH operations never block the main thread)
# ---------------------------------------------------------------------------

class SSHConnectionWorker(QThread):
    """
    Runs SSHConnector.connect() in a background thread.
    Fix #1: GUI thread is never blocked by network/crypto operations.
    """
    connected = Signal(object)            # SSHSession
    passphrase_required = Signal(str)     # key_path
    auth_required = Signal()              # falls back to password
    host_key_unknown = Signal(str, str, str)  # hostname, key_type, fingerprint
    error = Signal(str)

    def __init__(
        self,
        connector: SSHConnector,
        host: str,
        port: int,
        user: str,
        custom_key_path: Optional[str] = None,
        key_passphrase: Optional[str] = None,
        timeout: int = 10,
        cols: int = 80,
        rows: int = 24,
        trusted_fingerprints: Optional[Set[str]] = None,
        parent: Optional[QObject] = None
    ):
        super().__init__(parent)
        self.connector = connector
        self.host = host
        self.port = port
        self.user = user
        self.custom_key_path = custom_key_path
        self.key_passphrase = key_passphrase
        self.timeout = timeout
        self.cols = cols
        self.rows = rows
        self.trusted_fingerprints = trusted_fingerprints or set()

    def run(self) -> None:
        try:
            session = self.connector.connect(
                host=self.host,
                port=self.port,
                user=self.user,
                custom_key_path=self.custom_key_path,
                key_passphrase=self.key_passphrase,
                timeout=self.timeout,
                cols=self.cols,
                rows=self.rows,
                trusted_fingerprints=self.trusted_fingerprints
            )
            self.connected.emit(session)
        except SSHKeyPassphraseRequiredException as e:
            self.passphrase_required.emit(e.key_path)
        except SSHAuthRequiredException:
            self.auth_required.emit()
        except SSHUnknownHostException as e:
            self.host_key_unknown.emit(e.hostname, e.key_type, e.fingerprint)
        except Exception as e:
            self.error.emit(str(e))


class SSHDeployWorker(QThread):
    """
    Runs SSHConnector.deploy_key_and_connect() in a background thread.
    Fix #1: key deployment (password auth + SFTP + key reconnect) never blocks GUI.
    """
    success = Signal(object, str)   # SSHSession, i18n key
    progress = Signal(str)          # status message
    host_key_unknown = Signal(str, str, str)  # hostname, key_type, fingerprint
    error = Signal(str)

    def __init__(
        self,
        connector: SSHConnector,
        host: str,
        port: int,
        user: str,
        password: str,
        custom_key_path: Optional[str] = None,
        key_passphrase: Optional[str] = None,
        timeout: int = 10,
        cols: int = 80,
        rows: int = 24,
        trusted_fingerprints: Optional[Set[str]] = None,
        parent: Optional[QObject] = None
    ):
        super().__init__(parent)
        self.connector = connector
        self.host = host
        self.port = port
        self.user = user
        self.password = password
        self.custom_key_path = custom_key_path
        self.key_passphrase = key_passphrase
        self.timeout = timeout
        self.cols = cols
        self.rows = rows
        self.trusted_fingerprints = trusted_fingerprints or set()

    def run(self) -> None:
        try:
            session, i18n_key = self.connector.deploy_key_and_connect(
                host=self.host,
                port=self.port,
                user=self.user,
                password=self.password,
                custom_key_path=self.custom_key_path,
                key_passphrase=self.key_passphrase,
                timeout=self.timeout,
                cols=self.cols,
                rows=self.rows,
                on_progress=self.progress.emit,
                trusted_fingerprints=self.trusted_fingerprints
            )
            self.success.emit(session, i18n_key)
        except SSHUnknownHostException as e:
            self.host_key_unknown.emit(e.hostname, e.key_type, e.fingerprint)
        except Exception as e:
            self.error.emit(str(e))
