"""
SSH Connector for CyberSSH.
Handles Paramiko SSH connection, encrypted key unlocking, key-first authentication,
automated key deployment fallback, interactive PTY sessions, and asynchronous streaming.
"""
import os
import sys
import time
import socket
import threading
from typing import Optional, Tuple, Callable
from dataclasses import dataclass

import paramiko
from PySide6.QtCore import QObject, Signal, QThread

from app.ssh_key_manager import SSHKeyManager


class SSHAuthRequiredException(Exception):
    """Raised when key-based authentication fails and user password is required."""
    def __init__(self, message: str = "SSH Key rejected by remote server. Password required for key installation."):
        super().__init__(message)


class SSHKeyPassphraseRequiredException(Exception):
    """Raised when the private key is encrypted and requires a passphrase to unlock."""
    def __init__(self, key_path: str):
        self.key_path = key_path
        super().__init__(f"Private key {key_path} requires a passphrase.")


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
        self._stop_requested = True
        self.wait(1000)


class SSHConnector:
    """Manages SSH connections with automatic key deployment and passphrase fallback."""

    def __init__(self, key_manager: Optional[SSHKeyManager] = None):
        self.key_manager = key_manager or SSHKeyManager()

    def load_private_key(self, key_path: str, passphrase: Optional[str] = None) -> Optional[paramiko.PKey]:
        """Attempts to load private key with optional passphrase."""
        if not os.path.exists(key_path):
            return None

        password = passphrase if passphrase else None
        # Try Ed25519 -> RSA -> Generic PKey
        for key_cls in (paramiko.Ed25519Key, paramiko.RSAKey, paramiko.ECDSAKey):
            try:
                return key_cls.from_private_key_file(key_path, password=password)
            except paramiko.PasswordRequiredException:
                raise SSHKeyPassphraseRequiredException(key_path)
            except Exception:
                continue

        try:
            return paramiko.PKey.from_private_key_file(key_path, password=password)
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
        rows: int = 24
    ) -> SSHSession:
        """
        Attempts to connect via SSH using the local public/private key.
        Handles encrypted keys and raises appropriate exceptions.
        """
        key_path = custom_key_path or self.key_manager.get_preferred_key_path()

        client = paramiko.SSHClient()
        client.set_missing_host_key_policy(paramiko.AutoAddPolicy())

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
                    key_filename=key_path if os.path.exists(key_path) else None,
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
        except Exception as e:
            client.close()
            raise e

        # Open interactive shell PTY
        channel = client.invoke_shell(term="xterm-256color", width=cols, height=rows)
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
        on_progress: Optional[Callable[[str], None]] = None
    ) -> Tuple[SSHSession, str]:
        """
        1. Connects with password.
        2. Uploads local public key into remote ~/.ssh/authorized_keys (chmod 700 / 600).
        3. Disconnects password session.
        4. Reconnects using newly deployed SSH key to ensure key authentication is functional.
        5. Returns active SSHSession and success message.
        """
        if on_progress:
            on_progress("Authenticating with password...")

        key_info = self.key_manager.ensure_keypair()
        pub_key_content = key_info.public_key_content.strip()

        # Step 1: Connect with password
        client = paramiko.SSHClient()
        client.set_missing_host_key_policy(paramiko.AutoAddPolicy())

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
        except Exception as e:
            client.close()
            raise Exception(f"Password authentication failed: {e}")

        if on_progress:
            on_progress("Configuring ~/.ssh/authorized_keys on remote server...")

        # Step 2: Ensure ~/.ssh exists with 700 and append public key with 600
        deploy_script = (
            "mkdir -p ~/.ssh && "
            "chmod 700 ~/.ssh && "
            f"echo '{pub_key_content}' >> ~/.ssh/authorized_keys && "
            "chmod 600 ~/.ssh/authorized_keys && "
            "sort -u ~/.ssh/authorized_keys -o ~/.ssh/authorized_keys"
        )

        stdin, stdout, stderr = client.exec_command(deploy_script, timeout=10)
        exit_status = stdout.channel.recv_exit_status()

        err_msg = stderr.read().decode("utf-8", errors="ignore").strip()
        client.close()

        if exit_status != 0:
            raise Exception(f"Failed to install public key on remote host (exit code {exit_status}): {err_msg}")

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
            rows=rows
        )

        return session, "SSH ключ успешно загружен на сервер и сессия активирована!"
