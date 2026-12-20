"""TV4 - unit and integration-safe checks for system resource monitoring.

Run: python3 -m unittest tests.test_system -v
"""

import os

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
import tempfile
import unittest
from types import SimpleNamespace
from unittest.mock import patch

from PySide6.QtWidgets import QApplication
from PySide6.QtCore import QCoreApplication
from ui.refresh_worker import RefreshWorker
from ui.system_panel import SystemPanel

from core.system_monitor import (
    SystemMonitor,
    get_system_stats,
    proc_cpu_percent,
    read_proc_cpu_times,
    read_proc_meminfo,
)


class TestSystemMonitor(unittest.TestCase):
    @patch("core.system_monitor.psutil.virtual_memory")
    @patch("core.system_monitor.psutil.cpu_percent")
    def test_cpu_baseline_and_ram_values(self, cpu_percent, virtual_memory):
        cpu_percent.side_effect = [0.0, 37.46]
        virtual_memory.return_value = SimpleNamespace(
            total=8 * 1024**3, available=3 * 1024**3
        )
        monitor = SystemMonitor()

        first = monitor.get_system_stats()
        second = monitor.get_system_stats()

        self.assertIsNone(first["cpu_percent"])
        self.assertEqual(second["cpu_percent"], 37.5)
        self.assertEqual(second["ram_used"], 5 * 1024**3)
        self.assertEqual(second["ram_total"], 8 * 1024**3)
        self.assertEqual(second["ram_percent"], 62.5)
        self.assertEqual(
            set(second),
            {"cpu_percent", "ram_used", "ram_total", "ram_percent"},
        )
        self.assertEqual(cpu_percent.call_count, 2)
        cpu_percent.assert_any_call(interval=None)

    @patch("core.system_monitor.psutil.virtual_memory")
    @patch("core.system_monitor.psutil.cpu_percent", return_value=12.0)
    def test_invalid_memory_fails_clearly(self, _cpu, virtual_memory):
        virtual_memory.return_value = SimpleNamespace(total=0, available=0)
        with self.assertRaisesRegex(ValueError, "memory"):
            SystemMonitor().get_system_stats()
        virtual_memory.return_value = SimpleNamespace(total=100, available=120)
        with self.assertRaisesRegex(ValueError, "memory"):
            SystemMonitor().get_system_stats()

    def test_live_psutil_stats(self):
        # A real OS read: no GUI or root privileges required.
        monitor = SystemMonitor()
        first = monitor.get_system_stats()
        second = monitor.get_system_stats()
        self.assertIsNone(first["cpu_percent"])
        self.assertIsInstance(second["cpu_percent"], float)
        self.assertGreaterEqual(second["cpu_percent"], 0)
        self.assertLessEqual(second["cpu_percent"], 100)
        self.assertGreater(second["ram_total"], 0)
        self.assertGreaterEqual(second["ram_used"], 0)
        self.assertLessEqual(second["ram_used"], second["ram_total"])
        self.assertGreaterEqual(second["ram_percent"], 0)
        self.assertLessEqual(second["ram_percent"], 100)

    def test_public_get_system_stats_contract(self):
        self.assertEqual(
            set(get_system_stats()),
            {"cpu_percent", "ram_used", "ram_total", "ram_percent"},
        )


class TestProcReferences(unittest.TestCase):
    def _temp_file(self, contents):
        file = tempfile.NamedTemporaryFile(mode="w", encoding="utf-8", delete=False)
        try:
            file.write(contents)
        finally:
            file.close()
        self.addCleanup(lambda: os.path.exists(file.name) and os.unlink(file.name))
        return file.name

    def test_read_proc_stat_cpu_times(self):
        path = self._temp_file(
            "cpu  100 20 30 200 10 5 3 2 80 0\ncpu0  25 5 8 50 2 0 1 0 20 0\n"
        )
        # guest=80 is already counted in user, not added a second time.
        self.assertEqual(read_proc_cpu_times(path), (210, 370))

    def test_proc_cpu_percent_two_samples(self):
        self.assertEqual(proc_cpu_percent((200, 300), (260, 400)), 40.0)
        self.assertIsNone(proc_cpu_percent((200, 300), (200, 300)))
        self.assertIsNone(proc_cpu_percent((200, 300), (190, 400)))

    def test_invalid_proc_stat(self):
        path = self._temp_file("intr 99\n")
        with self.assertRaisesRegex(ValueError, "CPU"):
            read_proc_cpu_times(path)

    def test_read_proc_meminfo_kb_to_bytes(self):
        path = self._temp_file(
            "MemTotal:      8000000 kB\n"
            "MemFree:       1000000 kB\n"
            "MemAvailable:  4000000 kB\n"
            "Buffers:        200000 kB\n"
            "Cached:         800000 kB\n"
        )
        result = read_proc_meminfo(path)
        self.assertEqual(result["MemTotal"], 8000000 * 1024)
        self.assertEqual(result["MemAvailable"], 4000000 * 1024)
        self.assertEqual(result["Cached"], 800000 * 1024)

    def test_missing_proc_meminfo_fields(self):
        path = self._temp_file("MemTotal: 100 kB\n")
        with self.assertRaisesRegex(ValueError, "MemAvailable"):
            read_proc_meminfo(path)

    @unittest.skipUnless(os.path.exists("/proc/stat"), "Linux /proc not available")
    def test_live_proc_reference(self):
        idle, total = read_proc_cpu_times()
        memory = read_proc_meminfo()
        self.assertGreaterEqual(total, idle)
        self.assertGreater(total, 0)
        self.assertGreater(memory["MemTotal"], 0)
        self.assertGreaterEqual(memory["MemTotal"], memory["MemAvailable"])


class TestSystemRefreshWorker(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.app = QCoreApplication.instance() or QCoreApplication([])

    def test_emits_system_stats_in_real_mode(self):
        worker = RefreshWorker(mock_mode=False)
        received_stats, errors, finished = [], [], []
        worker.system_stats_ready.connect(received_stats.append)
        worker.error_occurred.connect(errors.append)
        worker.finished.connect(lambda: finished.append(True))
        expected = {
            "cpu_percent": 12.3,
            "ram_used": 4096,
            "ram_total": 8192,
            "ram_percent": 50.0,
        }
        with (
            patch("ui.refresh_worker.get_processes", return_value=[]),
            patch("ui.refresh_worker.get_system_stats", return_value=expected),
        ):
            worker.collect()

        self.assertEqual(received_stats, [expected])
        self.assertEqual(errors, [])
        self.assertEqual(finished, [True])

    def test_mock_mode_uses_sample_file(self):
        worker = RefreshWorker(mock_mode=True)
        processes, stats, errors = [], [], []

        worker.processes_ready.connect(processes.append)
        worker.system_stats_ready.connect(stats.append)
        worker.error_occurred.connect(errors.append)

        with (
            patch("ui.refresh_worker.get_processes", side_effect=AssertionError("live read")),
            patch("ui.refresh_worker.get_system_stats", side_effect=AssertionError("live read")),
        ):
            worker.collect()

        expected = RefreshWorker.load_mock_data()
        self.assertEqual(errors, [])
        self.assertEqual([p.to_dict() for p in processes[0]], expected["processes"])
        self.assertEqual(stats[0], expected["system"])

    def test_system_monitor_failure_reports_error_without_crash(self):
        worker = RefreshWorker(mock_mode=False)
        received_stats, errors, finished = [], [], []
        worker.system_stats_ready.connect(received_stats.append)
        worker.error_occurred.connect(errors.append)
        worker.finished.connect(lambda: finished.append(True))
        with (
            patch("ui.refresh_worker.get_processes", return_value=[]),
            patch("ui.refresh_worker.get_system_stats", side_effect=OSError("read failed")),
        ):
            worker.collect()

        self.assertEqual(received_stats, [None])
        self.assertTrue(any("System monitoring error" in e for e in errors))
        self.assertEqual(finished, [True])


class TestSystemPanel(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.app = QApplication.instance() or QApplication([])

    def test_system_panel_values(self):
        panel = SystemPanel()
        panel.update_stats({
            "cpu_percent": 31.5,
            "ram_used": 4 * 1024**3,
            "ram_total": 8 * 1024**3,
            "ram_percent": 50.0,
        })
        self.assertEqual(panel.cpu_bar.value(), 32)
        self.assertEqual(panel.ram_bar.value(), 50)
        self.assertIn("31.5%", panel.cpu_label.text())
        self.assertIn("4.00 / 8.00", panel.ram_label.text())

    def test_system_panel_missing_cpu(self):
        panel = SystemPanel()
        panel.update_stats({
            "cpu_percent": None,
            "ram_used": 0,
            "ram_total": 8 * 1024**3,
            "ram_percent": 0.0,
        })
        self.assertEqual(panel.cpu_bar.format(), "—")
        panel.update_stats(None)
        self.assertIn("Unavailable", panel.cpu_label.text())
        self.assertIn("Unavailable", panel.ram_label.text())


if __name__ == "__main__":
    unittest.main()
