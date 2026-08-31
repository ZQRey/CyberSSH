r"""
Configuration Manager for CyberSSH.
Stores server connections, user preferences, theme, language, and snippets in %APPDATA%\CyberSSH\config.json.
"""
import os
import json
import uuid
import time
import shutil
from typing import Dict, List, Any, Optional
from app.utils.helpers import get_appdata_dir


DEFAULT_CONFIG: Dict[str, Any] = {
    "version": "1.0.0",
    "theme": "cyberpunk_cyan",
    "language": "en",
    "ssh_settings": {
        "default_user": "root",
        "default_port": 22,
        "key_type": "ed25519",
        "key_path": "",
        "auto_push_key": True,
        "connection_timeout": 10,
        "keepalive_interval": 30,
        "auto_ping": True,
        "ping_interval_sec": 30
    },
    # Fix #22: created_at uses 0 as placeholder; real timestamp is set by add_server() at runtime.
    "servers": [
        {
            "id": "srv-default-01",
            "name": "Localhost SSH",
            "protocol": "ssh",
            "host": "127.0.0.1",
            "port": 22,
            "user": "root",
            "group": "Local Development",
            "tags": ["local", "test", "dev"],
            "color": "#00f3ff",
            "notes": "Local development SSH gateway",
            "key_path": "",
            "created_at": 0,
            "last_connected": None
        },
        {
            "id": "srv-default-02",
            "name": "CyberCore Gateway",
            "protocol": "ssh",
            "host": "192.168.1.100",
            "port": 22,
            "user": "root",
            "group": "Core Infrastructure",
            "tags": ["gateway", "production", "cybercore"],
            "color": "#b026ff",
            "notes": "Primary cybernetic gateway node",
            "key_path": "",
            "created_at": 0,
            "last_connected": None
        },
        {
            "id": "srv-default-03",
            "name": "Matrix Cloud Node",
            "protocol": "ssh",
            "host": "10.0.0.1",
            "port": 2222,
            "user": "admin",
            "group": "Cloud Cluster",
            "tags": ["cloud", "k8s", "matrix"],
            "color": "#00ff66",
            "notes": "Kubernetes worker node with custom port 2222",
            "key_path": "",
            "created_at": 0,
            "last_connected": None
        }
    ],
    "snippets": [
        {"name": "System Info", "command": "uname -a && cat /etc/os-release\n", "icon": "info"},
        {"name": "HTop", "command": "htop\n", "icon": "chart"},
        {"name": "BTop", "command": "btop\n", "icon": "chart"},
        {"name": "Disk Usage", "command": "df -h\n", "icon": "hard-drive"},
        {"name": "Memory", "command": "free -m\n", "icon": "cpu"},
        {"name": "Docker PS", "command": "docker ps --format 'table {{.Names}}\t{{.Status}}\t{{.Ports}}'\n", "icon": "container"},
        {"name": "Sockets", "command": "ss -tulpn\n", "icon": "network"},
        {"name": "Auth Log", "command": "sudo journalctl -u ssh -n 30 --no-pager\n", "icon": "file-text"},
        {"name": "Fast Reboot", "command": "sudo reboot\n", "icon": "power"}
    ],
    "ui_state": {
        "sidebar_collapsed": False,
        "selected_group": "All",
        "last_search_query": ""
    },
    # Fix #11: trusted host fingerprints stored persistently
    "trusted_host_keys": {}
}


class ConfigManager:
    """Manages application configuration in %APPDATA%\\CyberSSH\\config.json."""

    def __init__(self, config_path: Optional[str] = None):
        if config_path:
            self.config_file = config_path
        else:
            appdata = get_appdata_dir()
            self.config_file = os.path.join(appdata, "config.json")
        self.data: Dict[str, Any] = {}
        self.load()

    def load(self) -> None:
        """Loads configuration from JSON file or creates default if missing."""
        if not os.path.exists(self.config_file):
            self.data = json.loads(json.dumps(DEFAULT_CONFIG))
            self.save()
            return

        try:
            with open(self.config_file, "r", encoding="utf-8") as f:
                loaded = json.load(f)
                self.data = json.loads(json.dumps(DEFAULT_CONFIG))
                self._deep_update(self.data, loaded)
        except Exception as e:
            backup_file = f"{self.config_file}.bak.{int(time.time())}"
            try:
                shutil.copyfile(self.config_file, backup_file)
            except Exception:
                pass
            self.data = json.loads(json.dumps(DEFAULT_CONFIG))
            self.save()

    def save(self) -> bool:
        """Saves current configuration to JSON file safely."""
        try:
            os.makedirs(os.path.dirname(self.config_file), exist_ok=True)
            temp_file = f"{self.config_file}.tmp"
            with open(temp_file, "w", encoding="utf-8") as f:
                json.dump(self.data, f, indent=2, ensure_ascii=False)
            if os.path.exists(self.config_file):
                os.replace(temp_file, self.config_file)
            else:
                os.rename(temp_file, self.config_file)
            return True
        except Exception as e:
            print(f"[ConfigManager] Error saving config: {e}")
            return False

    def _deep_update(self, target: dict, source: dict) -> None:
        for k, v in source.items():
            if isinstance(v, dict) and k in target and isinstance(target[k], dict):
                self._deep_update(target[k], v)
            else:
                target[k] = v

    # ==================== Theme & Language ====================

    def get_active_theme(self) -> str:
        """Returns the active theme identifier (e.g. 'cyberpunk_cyan')."""
        theme_val = self.data.get("theme", "cyberpunk_cyan")
        if isinstance(theme_val, dict):
            return theme_val.get("name", "cyberpunk_cyan")
        return str(theme_val)

    def set_active_theme(self, theme_key: str) -> None:
        """Updates and persists the active theme in config.json."""
        self.data["theme"] = theme_key
        self.save()

    def get_language(self) -> str:
        """Returns the active language code ('en', 'ru', 'kk')."""
        return self.data.get("language", "en")

    def set_language(self, lang_code: str) -> None:
        """Updates and persists the active language in config.json."""
        self.data["language"] = lang_code
        self.save()

    # ==================== Server CRUD ====================

    def get_servers(self) -> List[Dict[str, Any]]:
        """Returns list of all configured servers."""
        return self.data.get("servers", [])

    def get_server(self, server_id: str) -> Optional[Dict[str, Any]]:
        """Finds a server by ID."""
        for srv in self.get_servers():
            if srv.get("id") == server_id:
                return srv
        return None

    def add_server(self, server_data: Dict[str, Any]) -> Dict[str, Any]:
        """Adds a new server to the configuration."""
        if "id" not in server_data or not server_data["id"]:
            server_data["id"] = f"srv-{uuid.uuid4().hex[:8]}"
        if "created_at" not in server_data:
            server_data["created_at"] = int(time.time())
        if "last_connected" not in server_data:
            server_data["last_connected"] = None
        if "color" not in server_data:
            server_data["color"] = "#00f3ff"
        if "group" not in server_data or not server_data["group"]:
            server_data["group"] = "Default"
        if "tags" not in server_data or not isinstance(server_data["tags"], list):
            server_data["tags"] = []
        if "protocol" not in server_data or not server_data["protocol"]:
            server_data["protocol"] = "ssh"

        self.data.setdefault("servers", []).append(server_data)
        self.save()
        return server_data

    def update_server(self, server_id: str, updated_data: Dict[str, Any]) -> bool:
        """Updates an existing server's configuration."""
        servers = self.get_servers()
        for idx, srv in enumerate(servers):
            if srv.get("id") == server_id:
                created_at = srv.get("created_at")
                updated_data["id"] = server_id
                if created_at:
                    updated_data["created_at"] = created_at
                if "protocol" not in updated_data:
                    updated_data["protocol"] = srv.get("protocol", "ssh")
                servers[idx] = updated_data
                self.save()
                return True
        return False

    def delete_server(self, server_id: str) -> bool:
        """Deletes a server from the configuration."""
        servers = self.get_servers()
        initial_len = len(servers)
        self.data["servers"] = [s for s in servers if s.get("id") != server_id]
        if len(self.data["servers"]) < initial_len:
            self.save()
            return True
        return False

    def update_last_connected(self, server_id: str) -> None:
        """Updates last_connected timestamp for a server."""
        srv = self.get_server(server_id)
        if srv:
            srv["last_connected"] = int(time.time())
            self.save()

    def search_servers(self, query: str = "", group: str = "All") -> List[Dict[str, Any]]:
        """Filters servers by search query (name, host, user, tags) and group."""
        servers = self.get_servers()
        q = query.strip().lower()
        results = []

        for srv in servers:
            if group != "All" and srv.get("group") != group:
                continue

            if not q:
                results.append(srv)
                continue

            name = srv.get("name", "").lower()
            host = srv.get("host", "").lower()
            user = srv.get("user", "").lower()
            tags = " ".join(srv.get("tags", [])).lower()
            notes = srv.get("notes", "").lower()

            if q in name or q in host or q in user or q in tags or q in notes:
                results.append(srv)

        return results

    def get_groups(self) -> List[str]:
        """Returns sorted list of unique server groups."""
        groups = set()
        for srv in self.get_servers():
            grp = srv.get("group", "Default")
            if grp:
                groups.add(grp)
        return sorted(list(groups))

    # ==================== Snippets ====================

    def get_snippets(self) -> List[Dict[str, str]]:
        """Returns list of quick command snippets."""
        return self.data.get("snippets", [])

    def add_snippet(self, name: str, command: str, icon: str = "terminal") -> None:
        """Adds or updates a quick snippet."""
        snippets = self.data.setdefault("snippets", [])
        for s in snippets:
            if s.get("name") == name:
                s["command"] = command
                s["icon"] = icon
                self.save()
                return
        snippets.append({"name": name, "command": command, "icon": icon})
        self.save()

    def update_snippet(self, old_name: str, new_name: str, new_command: str, icon: str = "terminal") -> bool:
        """Updates an existing snippet's name and/or command."""
        snippets = self.data.setdefault("snippets", [])
        for s in snippets:
            if s.get("name") == old_name:
                s["name"] = new_name
                s["command"] = new_command
                s["icon"] = icon
                self.save()
                return True
        return False

    def delete_snippet(self, name: str) -> bool:
        """Deletes a snippet by name."""
        snippets = self.get_snippets()
        initial_len = len(snippets)
        self.data["snippets"] = [s for s in snippets if s.get("name") != name]
        if len(self.data["snippets"]) < initial_len:
            self.save()
            return True
        return False


    # ==================== Settings ====================

    def get_ssh_settings(self) -> Dict[str, Any]:
        """Returns SSH global settings."""
        return self.data.get("ssh_settings", DEFAULT_CONFIG["ssh_settings"])

    def update_ssh_settings(self, new_settings: Dict[str, Any]) -> None:
        """Updates SSH global settings."""
        self.data.setdefault("ssh_settings", {}).update(new_settings)
        self.save()

    # ==================== Trusted Host Keys (#11) ====================

    def is_host_trusted(self, fingerprint: str) -> bool:
        """Returns True if the given host fingerprint has been previously trusted."""
        return fingerprint in self.data.get("trusted_host_keys", {})

    def trust_host(self, host: str, fingerprint: str) -> None:
        """Persists a host fingerprint as trusted."""
        self.data.setdefault("trusted_host_keys", {})[fingerprint] = host
        self.save()
