"""Connect the process list, controls, system panel and refresh worker."""

from datetime import datetime


from PySide6.QtCore import (
    Qt, QThread, QTimer, Signal, Slot, QItemSelectionModel
)
from PySide6.QtWidgets import (
    QAbstractItemView, QDialog, QFormLayout, QHBoxLayout, QHeaderView,
    QLabel, QLineEdit, QMainWindow, QPushButton, QTableView,
    QVBoxLayout, QWidget,
)

from ui.process_controls import ProcessControls
from ui.refresh_worker import RefreshWorker
from ui.process_table_model import ProcessFilterModel, ProcessTableModel, STATUS_NAMES
from ui.system_panel import SystemPanel


class ProcessList(QWidget):
    refresh_requested = Signal()
    details_requested = Signal()
    selection_changed = Signal()
    count_changed = Signal(str)

    def __init__(self, parent=None):
        super().__init__(parent)
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)

        toolbar = QHBoxLayout()
        self.search_input = QLineEdit()
        self.search_input.setPlaceholderText("Search by PID or process name...")
        self.search_input.setClearButtonEnabled(True)
        self.refresh_button = QPushButton("Refresh")
        toolbar.addWidget(self.search_input)
        toolbar.addWidget(self.refresh_button)
        layout.addLayout(toolbar)

        self.table = QTableView()
        self.table.setSelectionBehavior(QAbstractItemView.SelectionBehavior.SelectRows)
        self.table.setSelectionMode(QAbstractItemView.SelectionMode.SingleSelection)
        self.table.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
        self.table.setAlternatingRowColors(True)
        self.table.verticalHeader().setVisible(False)
        layout.addWidget(self.table)

        self.model = ProcessTableModel(parent=self)
        self.proxy = ProcessFilterModel(parent=self)
        self.proxy.setSourceModel(self.model)
        self.table.setModel(self.proxy)
        self.table.setSortingEnabled(True)
        self.table.sortByColumn(5, Qt.SortOrder.DescendingOrder)
        header = self.table.horizontalHeader()
        header.setSectionResizeMode(QHeaderView.ResizeMode.Interactive)
        header.setSectionResizeMode(2, QHeaderView.ResizeMode.Stretch)
        for column, width in {0: 75, 1: 75, 3: 130, 4: 120, 5: 100, 6: 120}.items():
            self.table.setColumnWidth(column, width)

        self.search_input.textChanged.connect(self._on_search)
        self.refresh_button.clicked.connect(self._request_refresh)
        self.table.doubleClicked.connect(self._on_double_click)
        self.table.selectionModel().selectionChanged.connect(self._on_selection)
        self._update_count()

    def _request_refresh(self, _checked=False):
        self.refresh_requested.emit()

    def _on_search(self, text):
        self.proxy.set_search_text(text)
        self._update_count()
        self.selection_changed.emit()

    def _on_selection(self, *_):
        self.selection_changed.emit()

    def _on_double_click(self, _):
        self.details_requested.emit()

    def _update_count(self):
        total = self.model.rowCount()
        visible = self.proxy.rowCount()
        self.count_changed.emit(f"Processes: {total} | Visible: {visible}")

    def selected_process(self):
        selection = self.table.selectionModel().selectedRows()
        if not selection:
            return None
        source_index = self.proxy.mapToSource(selection[0])
        if not source_index.isValid():
            return None
        return self.model.get_process(source_index.row())

    def find_by_pid(self, pid):
        return next((item for item in self.model.processes if item.pid == pid), None)

    def update_processes(self, processes):
        selected = self.selected_process()
        key = (selected.pid, selected.create_time) if selected else None
        self.model.update_processes(processes)
        self._restore_selection(key)
        self._update_count()
        self.selection_changed.emit()

    def _restore_selection(self, key):
        if key is None:
            self.table.clearSelection()
            return

        source_row = self.model.find_process(*key)
        if source_row < 0:
            self.table.clearSelection()
            return

        source_index = self.model.index(source_row, 0)
        proxy_index = self.proxy.mapFromSource(source_index)
        if not proxy_index.isValid():
            self.table.clearSelection()
            return

        flags = (
            QItemSelectionModel.SelectionFlag.ClearAndSelect
            | QItemSelectionModel.SelectionFlag.Rows
        )
        self.table.selectionModel().setCurrentIndex(proxy_index, flags)


def show_process_details(parent, process):
    dialog = QDialog(parent)
    dialog.setWindowTitle("Process Details")
    dialog.setMinimumWidth(350)
    layout = QFormLayout(dialog)

    cpu_text = (
        "—" if process.cpu_percent is None else f"{process.cpu_percent:.1f}%"
    )
    created = datetime.fromtimestamp(process.create_time).strftime("%Y-%m-%d %H:%M:%S")
    fields = [
        ("PID", process.pid),
        ("PPID", process.ppid),
        ("Name", process.name),
        ("User", process.username),
        ("Status", STATUS_NAMES.get(process.status, process.status)),
        ("CPU Usage", cpu_text),
        ("Memory (RSS)", f"{process.rss_bytes / 1024**2:.2f} MB"),
        ("Threads", process.num_threads),
        ("Create Time", created),
    ]
    for title, value in fields:
        label = QLabel(str(value))
        label.setTextFormat(Qt.TextFormat.PlainText)
        layout.addRow(title, label)

    close_button = QPushButton("Close")
    close_button.clicked.connect(dialog.accept)
    layout.addRow(close_button)
    dialog.exec()


class MainWindow(QMainWindow):
    refresh_requested = Signal()
    REFRESH_INTERVAL = 2000

    def __init__(self, mock_mode=False):
        super().__init__()
        self.mock_mode = mock_mode
        self.is_refreshing = False
        self.is_closing = False
        self.refresh_error = None

        title = "Linux Task Manager"
        self.setWindowTitle(f"{title} - MOCK MODE" if mock_mode else title)
        self.resize(1100, 650)

        central = QWidget(self)
        self.setCentralWidget(central)
        layout = QVBoxLayout(central)
        self.system_panel = SystemPanel(self)
        self.process_list = ProcessList(self)
        self.controls = ProcessControls(self.process_list, mock_mode, self)
        layout.addWidget(self.system_panel)
        layout.addWidget(self.process_list)
        layout.addWidget(self.controls)

        self.count_label = QLabel("Processes: 0 | Visible: 0")
        self.statusBar().addPermanentWidget(self.count_label)
        self.statusBar().showMessage("Ready")

        self.process_list.count_changed.connect(self.count_label.setText)
        self.process_list.refresh_requested.connect(self.request_refresh)
        self.process_list.details_requested.connect(self.show_details)
        self.controls.details_requested.connect(self.show_details)
        self.process_list.selection_changed.connect(self.controls.update_actions)
        self.controls.feedback.connect(self.show_feedback)

        self.setup_worker()
        self.request_refresh()

    def setup_worker(self):
        self.worker_thread = QThread(self)
        self.worker = RefreshWorker(mock_mode=self.mock_mode)
        self.worker.moveToThread(self.worker_thread)

        self.refresh_requested.connect(
            self.worker.collect, Qt.ConnectionType.QueuedConnection
        )
        self.worker.processes_ready.connect(
            self.on_processes_ready, Qt.ConnectionType.QueuedConnection
        )
        self.worker.system_stats_ready.connect(
            self.on_system_stats, Qt.ConnectionType.QueuedConnection
        )
        self.worker.error_occurred.connect(
            self.on_refresh_error, Qt.ConnectionType.QueuedConnection
        )
        self.worker.finished.connect(
            self.on_refresh_finished, Qt.ConnectionType.QueuedConnection
        )
        self.worker_thread.finished.connect(self.worker.deleteLater)
        self.worker_thread.start()

        self.timer = QTimer(self)
        self.timer.setInterval(self.REFRESH_INTERVAL)
        self.timer.timeout.connect(self.request_refresh)
        self.timer.start()

    @Slot()
    def request_refresh(self):
        if self.is_refreshing or self.is_closing:
            return
        self.is_refreshing = True
        self.refresh_error = None
        self.process_list.refresh_button.setEnabled(False)
        self.statusBar().showMessage("Refreshing process data...")
        self.refresh_requested.emit()

    @Slot(object)
    def on_processes_ready(self, processes):
        if self.is_closing:
            return
        self.process_list.update_processes(processes)
        self.controls.sync_processes()

    @Slot(object)
    def on_system_stats(self, stats):
        if not self.is_closing:
            self.system_panel.update_stats(stats)

    @Slot(str)
    def on_refresh_error(self, message):
        self.refresh_error = message
        self.statusBar().showMessage(message)

    @Slot()
    def on_refresh_finished(self):
        self.is_refreshing = False
        if self.is_closing:
            return
        self.process_list.refresh_button.setEnabled(True)
        if self.refresh_error is None:
            now = datetime.now().strftime("%H:%M:%S")
            self.statusBar().showMessage(f"Last refresh: {now}")

    @Slot()
    def show_details(self):
        process = self.process_list.selected_process()
        if process is not None:
            show_process_details(self, process)

    @Slot(str)
    def show_feedback(self, message):
        self.statusBar().showMessage(message, 5000)

    def closeEvent(self, event):
        self.is_closing = True
        self.timer.stop()
        self.worker_thread.quit()
        self.worker_thread.wait()
        event.accept()
