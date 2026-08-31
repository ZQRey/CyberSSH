"""
Server Monitor for CyberSSH.
Performs asynchronous background TCP ping checks and latency measurements for configured servers.
"""
import time
import socket
from typing import Dict, List, Optional
from PySide6.QtCore import QObject, Signal, QThread, QTimer

from app.utils.helpers import check_tcp_port


class PingWorker(QThread):
    """Checks latency for a single server in background."""
    finished_ping = Signal(str, bool, float)  # server_id, is_online, latency_ms

    def __init__(self, server_id: str, host: str, port: int, timeout: float = 2.0):
        super().__init__()
        self.server_id = server_id
        self.host = host
        self.port = port
        self.timeout = timeout

    def run(self) -> None:
        is_open, latency = check_tcp_port(self.host, self.port, timeout=self.timeout)
        self.finished_ping.emit(self.server_id, is_open, latency if latency is not None else 0.0)


class ServerMonitor(QObject):
    """Coordinates periodic and manual latency monitoring for server fleet."""
    status_updated = Signal(str, bool, float)  # server_id, is_online, latency_ms
    batch_completed = Signal()

    def __init__(self, interval_sec: int = 30, parent: Optional[QObject] = None):
        super().__init__(parent)
        self.interval_sec = interval_sec
        self.server_list: List[Dict] = []
        self._active_workers: List[PingWorker] = []

        self.timer = QTimer(self)
        self.timer.timeout.connect(self.ping_all)

    def set_servers(self, servers: List[Dict]) -> None:
        """Updates the list of servers to monitor."""
        self.server_list = list(servers)

    def start_monitoring(self) -> None:
        """Starts the periodic background ping timer."""
        self.ping_all()
        self.timer.start(self.interval_sec * 1000)

    def stop_monitoring(self) -> None:
        """Stops the periodic timer."""
        self.timer.stop()

    def ping_all(self) -> None:
        """Triggers ping check for all servers in the list."""
        for srv in self.server_list:
            self.ping_server(srv)

    def ping_server_by_id(self, server_id: str) -> None:
        """Triggers single server ping by ID."""
        for srv in self.server_list:
            if srv.get("id") == server_id:
                self.ping_server(srv)
                break

    def ping_server(self, server_dict: Dict) -> None:
        """Spawns a worker to ping a specific server."""
        server_id = server_dict.get("id", "")
        host = server_dict.get("host", "127.0.0.1")
        port = int(server_dict.get("port", 22))

        worker = PingWorker(server_id, host, port)
        worker.finished_ping.connect(self._on_worker_finished)
        self._active_workers.append(worker)
        worker.finished.connect(lambda: self._cleanup_worker(worker))
        worker.start()

    def _on_worker_finished(self, server_id: str, is_online: bool, latency: float) -> None:
        self.status_updated.emit(server_id, is_online, latency)

    def _cleanup_worker(self, worker: PingWorker) -> None:
        if worker in self._active_workers:
            self._active_workers.remove(worker)
        worker.deleteLater()  # Fix #2: explicitly schedule Qt object for deletion
        if not self._active_workers:
            self.batch_completed.emit()
