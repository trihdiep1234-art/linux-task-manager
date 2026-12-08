import unittest
from unittest.mock import patch

from PySide6.QtCore import QCoreApplication
from ui.refresh_worker import RefreshWorker


class TestSystemIntegration(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        cls.app = QCoreApplication.instance() or QCoreApplication([])

    def test_system_stats_signal(self):
        worker = RefreshWorker(mock_mode=False)
        received = []

        worker.system_stats_ready.connect(received.append)

        stats = {
            "cpu_percent": 25.0,
            "ram_used": 4096,
            "ram_total": 8192,
            "ram_percent": 50.0,
        }

        with (
            patch("ui.refresh_worker.get_processes", return_value=[]),
            patch("ui.refresh_worker.get_system_stats", return_value=stats),
        ):
            worker.collect()

        self.assertEqual(received, [stats])

    def test_system_error(self):
        worker = RefreshWorker(mock_mode=False)
        errors = []

        worker.error_occurred.connect(errors.append)

        with (
            patch("ui.refresh_worker.get_processes", return_value=[]),
            patch(
                "ui.refresh_worker.get_system_stats",
                side_effect=OSError("Read failed"),
            ),
        ):
            worker.collect()

        self.assertTrue(errors)


if __name__ == "__main__":
    unittest.main()