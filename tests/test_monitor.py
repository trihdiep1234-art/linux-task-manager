# Run: PYTHONPATH=. python3 -m unittest discover -s tests -p "test_monitor.py" -v
import os
import time
import unittest
import psutil
from core.models import ProcessInfo
from core.proc_reader import read_proc_status
from core.process_monitor import ProcessMonitor

class TestProcessMonitor(unittest.TestCase):
    def test_structure_and_cpu_sampling(self):
        monitor = ProcessMonitor()
        first_snapshot = monitor.get_processes()
        self.assertGreater(len(first_snapshot), 0)
        for proc in first_snapshot:
            self.assertIsInstance(proc, ProcessInfo)
            self.assertIsNone(proc.cpu_percent)
            self.assertGreaterEqual(proc.rss_bytes, 0)
        time.sleep(0.5)
        second_snapshot = monitor.get_processes()
        sampled_count = 0
        for proc in second_snapshot:
            if proc.cpu_percent is not None:
                sampled_count += 1
        self.assertGreater(sampled_count, 0)

    def test_non_existent_pid(self):
        result = read_proc_status(9999999)
        self.assertIsNone(result)

    def test_cross_check(self):
        current_pid = os.getpid()
        proc_data = read_proc_status(current_pid)
        ps_proc = psutil.Process(current_pid)
        self.assertIsNotNone(proc_data)
        self.assertEqual(proc_data["pid"], ps_proc.pid)
        self.assertEqual(proc_data["ppid"], ps_proc.ppid())
        self.assertEqual(proc_data["name"], ps_proc.name())
        self.assertEqual(proc_data["num_threads"], ps_proc.num_threads())

if __name__ == "__main__":
    unittest.main()