
import os
import unittest

os.environ.setdefault(
    "QT_QPA_PLATFORM",
    "offscreen"
)

from PySide6.QtCore import Qt
from PySide6.QtWidgets import QApplication

from core.models import get_mock_processes

from ui.main_window import ProcessList
from ui.process_controls import ProcessControls

from ui.process_table_model import (
    ProcessTableModel,
    ProcessFilterModel,
    SORT_ROLE
)

class TestProcessTableModel(unittest.TestCase):

    @classmethod
    def setUpClass(cls):

        cls.app = (
            QApplication.instance()
            or QApplication([])
        )

    def setUp(self):

        self.processes = get_mock_processes()

        self.model = ProcessTableModel(
            self.processes
        )

        self.proxy = ProcessFilterModel()

        self.proxy.setSourceModel(self.model)

    def test_table_structure(self):

        self.assertEqual(
            self.model.rowCount(),
            len(self.processes)
        )

        self.assertEqual(
            self.model.columnCount(),
            7
        )

    def test_search_by_pid(self):

        self.proxy.set_search_text("2450")

        self.assertEqual(
            self.proxy.rowCount(),
            1
        )

        index = self.proxy.index(0, 0)

        self.assertEqual(
            self.proxy.data(index),
            2450
        )

    def test_search_by_name(self):

        self.proxy.set_search_text("PYTHON")

        self.assertEqual(
            self.proxy.rowCount(),
            1
        )

    def test_cpu_none(self):

        index = self.model.index(2, 5)

        self.assertEqual(
            self.model.data(index),
            "—"
        )

        self.assertEqual(
            self.model.data(index, SORT_ROLE),
            -1.0
        )

    def test_cpu_sorting(self):

        self.proxy.sort(
            5,
            Qt.SortOrder.DescendingOrder
        )

        index = self.proxy.index(0, 0)

        self.assertEqual(
            self.proxy.data(index),
            2450
        )

    def test_memory_sorting(self):

        self.proxy.sort(
            6,
            Qt.SortOrder.DescendingOrder
        )

        index = self.proxy.index(0, 0)

        self.assertEqual(
            self.proxy.data(index),
            2450
        )

    def test_process_identity(self):

        process = self.processes[1]

        row = self.model.find_process(
            process.pid,
            process.create_time
        )

        self.assertEqual(row, 1)

        wrong_row = self.model.find_process(
            process.pid,
            process.create_time + 100
        )

        self.assertEqual(wrong_row, -1)

    def test_process_removed(self):

        process = self.processes[1]

        remaining = [
            item
            for item in self.processes
            if item.pid != process.pid
        ]

        self.model.update_processes(remaining)

        row = self.model.find_process(
            process.pid,
            process.create_time
        )

        self.assertEqual(row, -1)


class TestUIComponents(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.app = QApplication.instance() or QApplication([])

    def test_selection_survives_snapshot_reordering(self):
        process_list = ProcessList()
        processes = get_mock_processes()
        process_list.update_processes(processes)
        process_list.table.selectRow(0)
        selected = process_list.selected_process()
        self.assertIsNotNone(selected)

        process_list.update_processes(list(reversed(processes)))
        restored = process_list.selected_process()
        self.assertIsNotNone(restored)
        self.assertEqual(
            (restored.pid, restored.create_time),
            (selected.pid, selected.create_time),
        )

    def test_process_controls_disabled_for_unregistered_process(self):
        process_list = ProcessList()
        process_list.update_processes(get_mock_processes())
        process_list.table.selectRow(0)
        controls = ProcessControls(process_list, mock_mode=False)
        controls.update_actions()
        self.assertTrue(controls.details_button.isEnabled())
        self.assertFalse(controls.suspend_button.isEnabled())
        self.assertFalse(controls.resume_button.isEnabled())
        self.assertFalse(controls.terminate_button.isEnabled())


if __name__ == "__main__":
    unittest.main()
