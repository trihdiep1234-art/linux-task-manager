"""Collect process and system statistics outside the GUI thread."""

import json
from pathlib import Path

from PySide6.QtCore import QObject, Signal, Slot

from core.models import ProcessInfo
from core.process_monitor import get_processes
from core.system_monitor import get_system_stats


class RefreshWorker(QObject):
    processes_ready = Signal(object)
    system_stats_ready = Signal(object)
    error_occurred = Signal(str)
    finished = Signal()

    def __init__(self, mock_mode=False):
        super().__init__()
        self.mock_mode = mock_mode

    @staticmethod
    def load_mock_data():
        path = Path(__file__).resolve().parent.parent / "sample_data" / "process_snapshot.json"
        with path.open(encoding="utf-8") as file:
            return json.load(file)

    @Slot()
    def collect(self):
        try:
            if self.mock_mode:
                try:
                    data = self.load_mock_data()
                except (OSError, ValueError, KeyError) as error:
                    self.error_occurred.emit(f"Sample data error: {error}")
                    self.system_stats_ready.emit(None)
                    return
            else:
                data = None

            try:
                processes = (
                    [ProcessInfo(**item) for item in data["processes"]]
                    if data is not None else get_processes()
                )
                self.processes_ready.emit(processes)
            except Exception as error:
                self.error_occurred.emit(f"Process monitoring error: {error}")

            try:
                stats = data["system"] if data is not None else get_system_stats()
                self.system_stats_ready.emit(stats)
            except Exception as error:
                self.system_stats_ready.emit(None)
                self.error_occurred.emit(f"System monitoring error: {error}")
        finally:
            self.finished.emit()
