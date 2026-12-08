import time
from PySide6.QtCore import QObject, Signal, Slot

from core.models import get_mock_processes
from core.process_monitor import get_processes
import threading

# TV4 chưa hoàn thành module system_monitor.
# Cho phép GUI hoạt động độc lập trong thời gian chờ.
try:
    from core.system_monitor import get_system_stats

except ModuleNotFoundError as error:
    if error.name != "core.system_monitor":
        raise

    get_system_stats = None

class RefreshWorker(QObject):

    processes_ready = Signal(object)
    system_stats_ready = Signal(object)

    error_occurred = Signal(str)
    finished = Signal()

    def __init__(self, mock_mode=False):
        super().__init__()

        self.mock_mode = mock_mode

    @Slot()
    def collect(self):
        time.sleep(4)
        
        try:
            # Thu thập danh sách tiến trình
            try:
                if self.mock_mode:
                    processes = get_mock_processes()

                else:
                    processes = get_processes()

                self.processes_ready.emit(processes)

            except Exception as error:
                self.error_occurred.emit(
                    f"Process monitoring error: {error}"
                )

            # Thu thập CPU/RAM toàn hệ thống
            try:
                if self.mock_mode:

                    stats = {
                        "cpu_percent": 32.5,
                        "ram_used": 4 * 1024 ** 3,
                        "ram_total": 8 * 1024 ** 3,
                        "ram_percent": 50.0
                    }

                elif get_system_stats is not None:
                    stats = get_system_stats()

                else:
                    stats = None

                self.system_stats_ready.emit(stats)

            except Exception as error:
                self.system_stats_ready.emit(None)

                self.error_occurred.emit(
                    f"System monitoring error: {error}"
                )

        finally:
            # Luôn thông báo hoàn thành, kể cả khi có lỗi
            self.finished.emit()

        print("Worker thread:", threading.get_ident())