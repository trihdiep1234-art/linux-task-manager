
import os
from datetime import datetime
import threading

from PySide6.QtCore import (
    Qt,
    QThread,
    QTimer,
    Signal,
    Slot,
    QItemSelectionModel
)

from PySide6.QtWidgets import (
    QMainWindow,
    QWidget,
    QVBoxLayout,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QPushButton,
    QProgressBar,
    QTableView,
    QHeaderView,
    QAbstractItemView,
    QMessageBox,
    QGroupBox,
    QFormLayout,
    QDialog
)

from core.process_control import (
    terminate,
    suspend,
    resume
)

from ui.process_table_model import (
    ProcessTableModel,
    ProcessFilterModel,
    STATUS_NAMES
)

from ui.refresh_worker import RefreshWorker

class MainWindow(QMainWindow):

    refresh_requested = Signal()

    REFRESH_INTERVAL = 2000

    def __init__(self, mock_mode=False):
        super().__init__()

        self.mock_mode = mock_mode
        self.is_refreshing = False
        self.is_closing = False
        self.demo_key = None
        self.refresh_error = None

        self.setup_ui()
        self.setup_model()
        self.connect_signals()
        self.setup_worker()

        self.request_refresh()

    # ==========================================
    # 1. XÂY DỰNG GIAO DIỆN
    # ==========================================

    def setup_ui(self):

        title = "Linux Task Manager"

        if self.mock_mode:
            title += " - MOCK MODE"

        self.setWindowTitle(title)
        self.resize(1100, 650)

        central_widget = QWidget()
        self.setCentralWidget(central_widget)

        main_layout = QVBoxLayout(central_widget)

        # ---------- System Overview ----------

        system_group = QGroupBox("System Resources")
        system_layout = QHBoxLayout(system_group)

        cpu_layout = QVBoxLayout()

        self.cpu_label = QLabel("CPU Usage: —")
        self.cpu_bar = QProgressBar()
        self.cpu_bar.setRange(0, 100)
        self.cpu_bar.setFormat("—")

        cpu_layout.addWidget(self.cpu_label)
        cpu_layout.addWidget(self.cpu_bar)

        ram_layout = QVBoxLayout()

        self.ram_label = QLabel("Memory Usage: —")
        self.ram_bar = QProgressBar()
        self.ram_bar.setRange(0, 100)
        self.ram_bar.setFormat("—")

        ram_layout.addWidget(self.ram_label)
        ram_layout.addWidget(self.ram_bar)

        system_layout.addLayout(cpu_layout)
        system_layout.addLayout(ram_layout)

        main_layout.addWidget(system_group)

        # ---------- Search & Refresh ----------

        toolbar_layout = QHBoxLayout()

        self.search_input = QLineEdit()
        self.search_input.setPlaceholderText(
            "Search by PID or process name..."
        )
        self.search_input.setClearButtonEnabled(True)

        self.refresh_button = QPushButton("Refresh")

        toolbar_layout.addWidget(self.search_input)
        toolbar_layout.addWidget(self.refresh_button)

        main_layout.addLayout(toolbar_layout)

        # ---------- Process Table ----------

        self.table = QTableView()

        self.table.setSelectionBehavior(
            QAbstractItemView.SelectionBehavior.SelectRows
        )

        self.table.setSelectionMode(
            QAbstractItemView.SelectionMode.SingleSelection
        )

        self.table.setEditTriggers(
            QAbstractItemView.EditTrigger.NoEditTriggers
        )

        self.table.setAlternatingRowColors(True)
        self.table.verticalHeader().setVisible(False)

        main_layout.addWidget(self.table)

        # ---------- Demo Process ----------

        demo_layout = QHBoxLayout()

        self.demo_pid_input = QLineEdit()
        self.demo_pid_input.setPlaceholderText(
            "Enter CHILD_PID from demo_fork.py"
        )

        self.demo_button = QPushButton("Register Demo PID")

        self.demo_label = QLabel("No demo process registered")

        demo_layout.addWidget(self.demo_pid_input)
        demo_layout.addWidget(self.demo_button)
        demo_layout.addWidget(self.demo_label)

        main_layout.addLayout(demo_layout)

        # ---------- Process Actions ----------

        actions_layout = QHBoxLayout()

        self.selected_label = QLabel("No process selected")

        self.details_button = QPushButton("Details")
        self.suspend_button = QPushButton("Suspend")
        self.resume_button = QPushButton("Resume")
        self.terminate_button = QPushButton("Terminate")

        actions_layout.addWidget(self.selected_label)
        actions_layout.addStretch()

        actions_layout.addWidget(self.details_button)
        actions_layout.addWidget(self.suspend_button)
        actions_layout.addWidget(self.resume_button)
        actions_layout.addWidget(self.terminate_button)

        main_layout.addLayout(actions_layout)

        # ---------- Status Bar ----------

        self.count_label = QLabel("Processes: 0")

        self.statusBar().addPermanentWidget(self.count_label)

        self.statusBar().showMessage("Ready")

        self.details_button.setEnabled(False)
        self.suspend_button.setEnabled(False)
        self.resume_button.setEnabled(False)
        self.terminate_button.setEnabled(False)

        if self.mock_mode:
            self.demo_pid_input.setEnabled(False)
            self.demo_button.setEnabled(False)

            self.demo_label.setText(
                "Process control disabled in mock mode"
            )

    # ==========================================
    # 2. MODEL / VIEW
    # ==========================================

    def setup_model(self):

        self.process_model = ProcessTableModel(parent=self)

        self.proxy_model = ProcessFilterModel(parent=self)

        self.proxy_model.setSourceModel(self.process_model)

        self.table.setModel(self.proxy_model)

        self.table.setSortingEnabled(True)

        self.table.sortByColumn(
            5,
            Qt.SortOrder.DescendingOrder
        )

        header = self.table.horizontalHeader()

        header.setSectionResizeMode(
            QHeaderView.ResizeMode.Interactive
        )

        header.setSectionResizeMode(
            2,
            QHeaderView.ResizeMode.Stretch
        )

        self.table.setColumnWidth(0, 75)
        self.table.setColumnWidth(1, 75)
        self.table.setColumnWidth(3, 130)
        self.table.setColumnWidth(4, 120)
        self.table.setColumnWidth(5, 100)
        self.table.setColumnWidth(6, 120)

    def connect_signals(self):

        self.search_input.textChanged.connect(
            self.on_search_changed
        )

        self.refresh_button.clicked.connect(
            self.request_refresh
        )

        self.table.selectionModel().selectionChanged.connect(
            self.update_action_buttons
        )

        self.details_button.clicked.connect(
            self.show_process_details
        )

        self.table.doubleClicked.connect(
            self.show_process_details
        )

        self.demo_button.clicked.connect(
            self.register_demo_process
        )

        self.suspend_button.clicked.connect(
            lambda: self.handle_process_action("suspend")
        )

        self.resume_button.clicked.connect(
            lambda: self.handle_process_action("resume")
        )

        self.terminate_button.clicked.connect(
            lambda: self.handle_process_action("terminate")
        )

    # ==========================================
    # 3. THREADING & PERIODIC REFRESH
    # ==========================================

    def setup_worker(self):

        # Tạo một worker thread tồn tại suốt vòng đời app
        self.worker_thread = QThread(self)

        self.worker = RefreshWorker(
            mock_mode=self.mock_mode
        )

        self.worker.moveToThread(self.worker_thread)

        # Yêu cầu thu thập được đưa vào event loop của worker
        self.refresh_requested.connect(
            self.worker.collect,
            Qt.ConnectionType.QueuedConnection
        )

        # Kết quả được chuyển về main thread
        self.worker.processes_ready.connect(
            self.on_processes_ready,
            Qt.ConnectionType.QueuedConnection
        )

        self.worker.system_stats_ready.connect(
            self.update_system_stats,
            Qt.ConnectionType.QueuedConnection
        )

        self.worker.error_occurred.connect(
            self.on_refresh_error,
            Qt.ConnectionType.QueuedConnection
        )

        self.worker.finished.connect(
            self.on_refresh_finished,
            Qt.ConnectionType.QueuedConnection
        )

        self.worker_thread.finished.connect(
            self.worker.deleteLater
        )

        self.worker_thread.start()

        # QTimer chạy trên main thread
        self.timer = QTimer(self)

        self.timer.setInterval(self.REFRESH_INTERVAL)

        self.timer.timeout.connect(
            self.request_refresh
        )

        self.timer.start()

    @Slot()
    def request_refresh(self):

        # Không gửi thêm yêu cầu nếu worker đang bận
        if self.is_refreshing or self.is_closing:
            return

        self.is_refreshing = True
        self.refresh_error = None

        self.refresh_button.setEnabled(False)

        self.statusBar().showMessage(
            "Refreshing process data..."
        )

        self.refresh_requested.emit()
        print("Main thread:", threading.get_ident())
    
    @Slot(object)
    def on_processes_ready(self, processes):

        if self.is_closing:
            return

        # Lưu định danh của tiến trình đang chọn
        selected_process = self.get_selected_process()

        selected_key = None

        if selected_process is not None:
            selected_key = (
                selected_process.pid,
                selected_process.create_time
            )

        # Cập nhật snapshot trên main thread
        self.process_model.update_processes(processes)

        # Kiểm tra tiến trình demo còn tồn tại không
        if self.demo_key is not None:

            row = self.process_model.find_process(
                *self.demo_key
            )

            if row == -1:
                self.demo_key = None

                self.demo_label.setText(
                    "Demo process no longer available"
                )

        # Khôi phục lựa chọn sau khi refresh
        if selected_key is not None:
            self.restore_selection(selected_key)

        self.update_process_count()
        self.update_action_buttons()

    @Slot(str)
    def on_refresh_error(self, message):

        self.refresh_error = message

        self.statusBar().showMessage(message)

    @Slot()
    def on_refresh_finished(self):

        self.is_refreshing = False

        if self.is_closing:
            return

        self.refresh_button.setEnabled(True)

        if self.refresh_error is None:

            current_time = datetime.now().strftime(
                "%H:%M:%S"
            )

            self.statusBar().showMessage(
                f"Last refresh: {current_time}"
            )

    # ==========================================
    # 4. SEARCH & SELECTION
    # ==========================================

    @Slot(str)
    def on_search_changed(self, text):

        self.proxy_model.set_search_text(text)

        self.update_process_count()
        self.update_action_buttons()

    def update_process_count(self):

        total = self.process_model.rowCount()
        visible = self.proxy_model.rowCount()

        self.count_label.setText(
            f"Processes: {total} | Visible: {visible}"
        )

    def get_selected_process(self):

        selected_rows = (
            self.table.selectionModel().selectedRows()
        )

        if not selected_rows:
            return None

        # Index trên bảng là index của Proxy Model
        proxy_index = selected_rows[0]

        # Chuyển về index thực của Source Model
        source_index = self.proxy_model.mapToSource(
            proxy_index
        )

        if not source_index.isValid():
            return None

        return self.process_model.get_process(
            source_index.row()
        )

    def restore_selection(self, process_key):

        pid, create_time = process_key

        source_row = self.process_model.find_process(
            pid,
            create_time
        )

        if source_row == -1:
            self.table.clearSelection()
            return

        source_index = self.process_model.index(
            source_row,
            0
        )

        proxy_index = self.proxy_model.mapFromSource(
            source_index
        )

        if not proxy_index.isValid():
            self.table.clearSelection()
            return

        self.table.selectionModel().setCurrentIndex(
            proxy_index,
            (
                QItemSelectionModel.SelectionFlag.ClearAndSelect
                | QItemSelectionModel.SelectionFlag.Rows
            )
        )

    # ==========================================
    # 5. PROCESS DETAILS
    # ==========================================

    def show_process_details(self):

        process = self.get_selected_process()

        if process is None:
            return

        dialog = QDialog(self)

        dialog.setWindowTitle("Process Details")
        dialog.setMinimumWidth(350)

        layout = QFormLayout(dialog)

        cpu_text = (
            "—"
            if process.cpu_percent is None
            else f"{process.cpu_percent:.1f}%"
        )

        create_time_text = datetime.fromtimestamp(
            process.create_time
        ).strftime("%Y-%m-%d %H:%M:%S")

        fields = [
            ("PID", process.pid),
            ("PPID", process.ppid),
            ("Name", process.name),
            ("User", process.username),
            (
                "Status",
                STATUS_NAMES.get(
                    process.status,
                    process.status
                )
            ),
            ("CPU Usage", cpu_text),
            (
                "Memory (RSS)",
                f"{process.rss_bytes / (1024 ** 2):.2f} MB"
            ),
            ("Threads", process.num_threads),
            ("Create Time", create_time_text)
        ]

        for name, value in fields:
            label = QLabel(str(value))
            label.setTextFormat(Qt.TextFormat.PlainText)

            layout.addRow(name, label)

        close_button = QPushButton("Close")
        close_button.clicked.connect(dialog.accept)

        layout.addRow(close_button)

        dialog.exec()

    # ==========================================
    # 6. PROCESS CONTROL
    # ==========================================

    def register_demo_process(self):

        if self.mock_mode:
            return

        try:
            pid = int(self.demo_pid_input.text().strip())

            if pid <= 1 or pid == os.getpid():
                raise ValueError

        except ValueError:
            QMessageBox.warning(
                self,
                "Invalid PID",
                "Please enter a valid demo CHILD_PID."
            )

            return

        process = next(
            (
                process
                for process in self.process_model.processes
                if process.pid == pid
            ),
            None
        )

        if process is None:

            QMessageBox.warning(
                self,
                "Process Not Found",
                "The demo PID is not in the current snapshot."
            )

            return

        answer = QMessageBox.question(
            self,
            "Register Demo Process",
            (
                f"Register {process.name} (PID {pid})?\n\n"
                "Confirm that this is the CHILD_PID "
                "printed by demo_fork.py."
            ),
            (
                QMessageBox.StandardButton.Yes
                | QMessageBox.StandardButton.No
            ),
            QMessageBox.StandardButton.No
        )

        if answer != QMessageBox.StandardButton.Yes:
            return

        self.demo_key = (
            process.pid,
            process.create_time
        )

        self.demo_label.setText(
            f"Demo PID: {process.pid}"
        )

        self.update_action_buttons()

    def update_action_buttons(self, *args):

        process = self.get_selected_process()

        has_selection = process is not None

        self.details_button.setEnabled(has_selection)

        if not has_selection:

            self.selected_label.setText(
                "No process selected"
            )

            self.suspend_button.setEnabled(False)
            self.resume_button.setEnabled(False)
            self.terminate_button.setEnabled(False)

            return

        self.selected_label.setText(
            f"{process.name} (PID {process.pid})"
        )

        process_key = (
            process.pid,
            process.create_time
        )

        can_control = (
            not self.mock_mode
            and process_key == self.demo_key
            and process.pid != os.getpid()
            and process.pid > 1
            and process.status not in ("Z", "X", "x")
        )

        self.suspend_button.setEnabled(
            can_control and process.status not in ("T", "t")
        )

        self.resume_button.setEnabled(
            can_control and process.status == "T"
        )

        self.terminate_button.setEnabled(can_control)

    def handle_process_action(self, action):

        process = self.get_selected_process()

        if process is None or self.mock_mode:
            return

        # Lưu định danh trước khi mở hộp thoại xác nhận
        process_key = (
            process.pid,
            process.create_time
        )

        if (
            process_key != self.demo_key
            or process.pid <= 1
            or process.pid == os.getpid()
            or process.status in ("Z", "X", "x")
        ):
            return

        actions = {
            "suspend": suspend,
            "resume": resume,
            "terminate": terminate
        }

        if action == "terminate":

            answer = QMessageBox.question(
                self,
                "Confirm Termination",
                (
                    f"Terminate {process.name} "
                    f"(PID {process.pid})?"
                ),
                (
                    QMessageBox.StandardButton.Yes
                    | QMessageBox.StandardButton.No
                ),
                QMessageBox.StandardButton.No
            )

            if answer != QMessageBox.StandardButton.Yes:
                return

        # Kiểm tra lại sau khi hộp thoại xác nhận đóng
        if process_key != self.demo_key:
            self.statusBar().showMessage(
                "Demo process is no longer available.",
                5000
            )
            return

        # Gọi API của TV2, không tự gửi signal
        control_function = actions[action]

        result = control_function(*process_key)

        if result["success"]:

            self.statusBar().showMessage(
                result["message"]
                + " Waiting for next refresh.",
                5000
            )

        else:
            QMessageBox.warning(
                self,
                "Process Control Error",
                result["message"]
            )

        # Không tự sửa trạng thái hoặc xóa tiến trình.
        # QTimer sẽ lấy trạng thái thực tế ở chu kỳ tiếp theo.

    # ==========================================
    # 7. SYSTEM MONITORING
    # ==========================================

    @Slot(object)
    def update_system_stats(self, stats):

        if self.is_closing:
            return

        if stats is None:

            self.cpu_label.setText("CPU Usage: Unavailable")
            self.ram_label.setText("Memory: Unavailable")

            self.cpu_bar.setValue(0)
            self.ram_bar.setValue(0)

            self.cpu_bar.setFormat("—")
            self.ram_bar.setFormat("—")

            return

        cpu_percent = stats["cpu_percent"]
        ram_percent = stats["ram_percent"]

        ram_used = stats["ram_used"] / (1024 ** 3)
        ram_total = stats["ram_total"] / (1024 ** 3)

        if cpu_percent is None:

            self.cpu_label.setText("CPU Usage: —")
            self.cpu_bar.setValue(0)
            self.cpu_bar.setFormat("—")

        else:

            self.cpu_label.setText(
                f"CPU Usage: {cpu_percent:.1f}%"
            )

            self.cpu_bar.setValue(round(cpu_percent))
            self.cpu_bar.setFormat(f"{cpu_percent:.1f}%")

        self.ram_label.setText(
            f"Memory: {ram_used:.2f} / {ram_total:.2f} GB"
        )

        self.ram_bar.setValue(round(ram_percent))
        self.ram_bar.setFormat("%p%")

    # ==========================================
    # 8. THREAD CLEANUP
    # ==========================================

    def closeEvent(self, event):

        self.is_closing = True

        # Ngừng tạo yêu cầu refresh mới
        self.timer.stop()

        # Yêu cầu event loop của worker thread kết thúc
        self.worker_thread.quit()

        # Chờ tác vụ đang thực hiện hoàn thành
        self.worker_thread.wait()

        event.accept()