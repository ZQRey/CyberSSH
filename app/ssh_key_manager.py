r"""
SSH Key Manager for CyberSSH.
Handles automatic detection, generation of ED25519 keypairs with optional passphrase protection
in %USERPROFILE%\.ssh\ and calculates fingerprints and OpenSSH representations.
"""
import os
import sys
import stat
import socket
import hashlib
import base64
from typing import Tuple, Optional
from dataclasses import dataclass

from cryptography.hazmat.primitives.asymmetric import ed25519
from cryptography.hazmat.primitives import serialization
from app.utils.helpers import get_ssh_dir


@dataclass
class KeyInfo:
    key_type: str
    private_path: str
    public_path: str
    public_key_content: str
    fingerprint: str
    is_newly_generated: bool
    is_encrypted: bool = False


class SSHKeyManager:
    r"""Manages local SSH keypairs (ED25519 default) in %USERPROFILE%\.ssh\."""

    def __init__(self, custom_ssh_dir: Optional[str] = None):
        self.ssh_dir = custom_ssh_dir or get_ssh_dir()
        self.ed25519_priv = os.path.join(self.ssh_dir, "id_ed25519")
        self.ed25519_pub = os.path.join(self.ssh_dir, "id_ed25519.pub")
        self.rsa_priv = os.path.join(self.ssh_dir, "id_rsa")
        self.rsa_pub = os.path.join(self.ssh_dir, "id_rsa.pub")

    def ensure_keypair(self) -> KeyInfo:
        """Checks if an ED25519 or RSA keypair exists in ~/.ssh/. If missing, auto-generates."""
        os.makedirs(self.ssh_dir, exist_ok=True)

        if os.path.exists(self.ed25519_priv) and os.path.exists(self.ed25519_pub):
            try:
                with open(self.ed25519_pub, "r", encoding="utf-8") as f:
                    pub_content = f.read().strip()
                fp = self.calculate_fingerprint(pub_content)
                is_enc = self.is_key_encrypted(self.ed25519_priv)
                return KeyInfo(
                    key_type="ED25519",
                    private_path=self.ed25519_priv,
                    public_path=self.ed25519_pub,
                    public_key_content=pub_content,
                    fingerprint=fp,
                    is_newly_generated=False,
                    is_encrypted=is_enc
                )
            except Exception as e:
                print(f"[SSHKeyManager] Error reading existing ED25519 key: {e}")

        if os.path.exists(self.rsa_priv) and os.path.exists(self.rsa_pub):
            try:
                with open(self.rsa_pub, "r", encoding="utf-8") as f:
                    pub_content = f.read().strip()
                fp = self.calculate_fingerprint(pub_content)
                is_enc = self.is_key_encrypted(self.rsa_priv)
                return KeyInfo(
                    key_type="RSA",
                    private_path=self.rsa_priv,
                    public_path=self.rsa_pub,
                    public_key_content=pub_content,
                    fingerprint=fp,
                    is_newly_generated=False,
                    is_encrypted=is_enc
                )
            except Exception as e:
                print(f"[SSHKeyManager] Error reading existing RSA key: {e}")

        return self.generate_ed25519_keypair()

    def is_key_encrypted(self, private_path: str) -> bool:
        """Checks if private key is encrypted with a passphrase."""
        if not os.path.exists(private_path):
            return False
        try:
            with open(private_path, "rb") as f:
                content = f.read()
            if b"ENCRYPTED" in content or b"Proc-Type: 4,ENCRYPTED" in content:
                return True
            if b"BEGIN OPENSSH PRIVATE KEY" in content:
                lines = [line.strip() for line in content.splitlines() if line.strip() and not line.startswith(b"-----")]
                raw = base64.b64decode(b"".join(lines))
                if raw.startswith(b"openssh-key-v1\x00"):
                    return not raw.startswith(b"openssh-key-v1\x00\x00\x00\x00\x04none\x00\x00\x00\x04none")
        except Exception:
            pass
        return False

    def generate_ed25519_keypair(
        self,
        passphrase: Optional[str] = None,
        comment: Optional[str] = None
    ) -> KeyInfo:
        """Generates a new ED25519 keypair with optional passphrase encryption."""
        os.makedirs(self.ssh_dir, exist_ok=True)

        private_key = ed25519.Ed25519PrivateKey.generate()

        if passphrase and passphrase.strip():
            enc_algo = serialization.BestAvailableEncryption(passphrase.strip().encode("utf-8"))
            is_encrypted = True
        else:
            enc_algo = serialization.NoEncryption()
            is_encrypted = False

        priv_bytes = private_key.private_bytes(
            encoding=serialization.Encoding.PEM,
            format=serialization.PrivateFormat.OpenSSH,
            encryption_algorithm=enc_algo
        )

        public_key = private_key.public_key()
        pub_bytes = public_key.public_bytes(
            encoding=serialization.Encoding.OpenSSH,
            format=serialization.PublicFormat.OpenSSH
        )

        if not comment:
            try:
                username = os.environ.get("USERNAME") or os.environ.get("USER") or "user"
                hostname = socket.gethostname() or "cyberssh"
                comment = f"{username}@{hostname}-CyberSSH"
            except Exception:
                comment = "cyberssh-generated"

        pub_content = f"{pub_bytes.decode('utf-8')} {comment}".strip()

        with open(self.ed25519_priv, "wb") as f:
            f.write(priv_bytes)
        try:
            os.chmod(self.ed25519_priv, stat.S_IRUSR | stat.S_IWUSR)
        except Exception:
            pass

        with open(self.ed25519_pub, "w", encoding="utf-8") as f:
            f.write(pub_content + "\n")

        fp = self.calculate_fingerprint(pub_content)

        return KeyInfo(
            key_type="ED25519",
            private_path=self.ed25519_priv,
            public_path=self.ed25519_pub,
            public_key_content=pub_content,
            fingerprint=fp,
            is_newly_generated=True,
            is_encrypted=is_encrypted
        )

    def calculate_fingerprint(self, public_key_str: str) -> str:
        """Calculates SHA256 OpenSSH fingerprint from public key string."""
        try:
            parts = public_key_str.strip().split()
            if len(parts) >= 2:
                raw_b64 = parts[1]
                key_bytes = base64.b64decode(raw_b64)
                digest = hashlib.sha256(key_bytes).digest()
                b64_fp = base64.b64encode(digest).decode("utf-8").rstrip("=")
                return f"SHA256:{b64_fp}"
        except Exception as e:
            print(f"[SSHKeyManager] Fingerprint calculation error: {e}")
        return "SHA256:unknown"

    def get_preferred_key_path(self) -> str:
        if os.path.exists(self.ed25519_priv):
            return self.ed25519_priv
        if os.path.exists(self.rsa_priv):
            return self.rsa_priv
        info = self.ensure_keypair()
        return info.private_path
