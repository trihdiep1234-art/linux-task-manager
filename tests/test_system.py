import unittest
from types import SimpleNamespace
from unittest.mock import patch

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
    def test_cpu_and_ram(self, cpu_mock, memory_mock):
        cpu_mock.side_effect = [0.0, 36.75]

        memory_mock.return_value = SimpleNamespace(
            total=8 * 1024**3,
            available=2 * 1024**3,
        )

        monitor = SystemMonitor()

        self.assertIsNone(
            monitor.get_system_stats()["cpu_percent"]
        )

        stats = monitor.get_system_stats()

        self.assertAlmostEqual(stats["cpu_percent"], 36.8)
        self.assertEqual(stats["ram_used"], 6 * 1024**3)
        self.assertEqual(stats["ram_total"], 8 * 1024**3)
        self.assertEqual(stats["ram_percent"], 75.0)

    def test_live_stats(self):
        stats = SystemMonitor().get_system_stats()

        self.assertIsNone(stats["cpu_percent"])
        self.assertGreater(stats["ram_total"], 0)
        self.assertGreaterEqual(stats["ram_used"], 0)
        self.assertLessEqual(
            stats["ram_used"], stats["ram_total"]
        )
        self.assertTrue(0 <= stats["ram_percent"] <= 100)

    def test_public_api(self):
        self.assertEqual(
            set(get_system_stats()),
            {
                "cpu_percent",
                "ram_used",
                "ram_total",
                "ram_percent",
            },
        )

    def test_cpu_formula(self):
        self.assertEqual(
            proc_cpu_percent((200, 300), (260, 400)),
            40.0,
        )

        self.assertIsNone(
            proc_cpu_percent((200, 300), (200, 300))
        )

    def test_proc_reads(self):
        idle, total = read_proc_cpu_times()
        memory = read_proc_meminfo()

        self.assertGreater(total, idle)
        self.assertGreater(
            memory["MemTotal"],
            memory["MemAvailable"],
        )

    @patch("core.system_monitor.psutil.virtual_memory")
    def test_invalid_memory(self, memory_mock):
        memory_mock.return_value = SimpleNamespace(
            total=0,
            available=0,
        )

        with self.assertRaises(ValueError):
            SystemMonitor().get_system_stats()


if __name__ == "__main__":
    unittest.main()