"""Demo-only process controls, maintained by TV2."""

import os

from PySide6.QtCore import Signal
from PySide6.QtWidgets import (
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QMessageBox,
    QPushButton,
    QVBoxLayout,
    QWidget,
)

from core.process_control import resume, suspend, terminate


class ProcessControls(QWidget):
    details_requested = Signal()
    feedback = Signal(str)

    ACTIONS = {
        "suspend": suspend,
        "resume": resume,
        "terminate": terminate,
    }

    def __init__(self, process_list, mock_mode=False, parent=None):
        super().__init__(parent)
        self.process_list = process_list
        self.mock_mode = mock_mode
        self.demo_key = None

        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        demo_row = QHBoxLayout()
        self.demo_pid_input = QLineEdit()
        self.demo_pid_input.setPlaceholderText("Enter CHILD_PID from demo_fork.py")
        self.demo_button = QPushButton("Register Demo PID")
        self.demo_label = QLabel("No demo process registered")
        demo_row.addWidget(self.demo_pid_input)
        demo_row.addWidget(self.demo_button)
        demo_row.addWidget(self.demo_label)
        layout.addLayout(demo_row)

        action_row = QHBoxLayout()
        self.selected_label = QLabel("No process selected")
        self.details_button = QPushButton("Details")
        self.suspend_button = QPushButton("Suspend")
        self.resume_button = QPushButton("Resume")
        self.terminate_button = QPushButton("Terminate")
        action_row.addWidget(self.selected_label)
        action_row.addStretch()
        for button in (
            self.details_button,
            self.suspend_button,
            self.resume_button,
            self.terminate_button,
        ):
            action_row.addWidget(button)
        layout.addLayout(action_row)

        self.demo_button.clicked.connect(self.register_demo)
        self.details_button.clicked.connect(self._request_details)
        self.suspend_button.clicked.connect(lambda: self.handle_action("suspend"))
        self.resume_button.clicked.connect(lambda: self.handle_action("resume"))
        self.terminate_button.clicked.connect(lambda: self.handle_action("terminate"))

        if mock_mode:
            self.demo_pid_input.setEnabled(False)
            self.demo_button.setEnabled(False)
            self.demo_label.setText("Process control disabled in mock mode")
        self.update_actions()

    def _request_details(self, _checked=False):
        self.details_requested.emit()

    def register_demo(self, _checked=False):
        if self.mock_mode:
            return
        try:
            pid = int(self.demo_pid_input.text().strip())
            if pid <= 1 or pid == os.getpid():
                raise ValueError
        except ValueError:
            QMessageBox.warning(self, "Invalid PID", "Please enter a valid demo CHILD_PID.")
            return

        process = self.process_list.find_by_pid(pid)
        if process is None:
            QMessageBox.warning(
                self, "Process Not Found", "The demo PID is not in the current snapshot."
            )
            return

        answer = QMessageBox.question(
            self,
            "Register Demo Process",
            f"Register {process.name} (PID {pid})?\n\n"
            "Confirm that this is the CHILD_PID printed by demo_fork.py.",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
            QMessageBox.StandardButton.No,
        )
        if answer != QMessageBox.StandardButton.Yes:
            return

        self.demo_key = (process.pid, process.create_time)
        self.demo_label.setText(f"Demo PID: {pid}")
        self.update_actions()

    def sync_processes(self):
        if self.demo_key is not None:
            row = self.process_list.model.find_process(*self.demo_key)
            if row < 0:
                self.demo_key = None
                self.demo_label.setText("Demo process no longer available")
        self.update_actions()

    def update_actions(self):
        process = self.process_list.selected_process()
        self.details_button.setEnabled(process is not None)
        if process is None:
            self.selected_label.setText("No process selected")
            self._set_control_enabled(False, False, False)
            return

        self.selected_label.setText(f"{process.name} (PID {process.pid})")
        can_control = (
            not self.mock_mode
            and (process.pid, process.create_time) == self.demo_key
            and process.pid > 1
            and process.pid != os.getpid()
            and process.status not in ("Z", "X", "x")
        )
        self._set_control_enabled(
            can_control and process.status not in ("T", "t"),
            can_control and process.status == "T",
            can_control,
        )

    def _set_control_enabled(self, suspend_enabled, resume_enabled, terminate_enabled):
        self.suspend_button.setEnabled(suspend_enabled)
        self.resume_button.setEnabled(resume_enabled)
        self.terminate_button.setEnabled(terminate_enabled)

    def handle_action(self, action):
        process = self.process_list.selected_process()
        if process is None or self.mock_mode:
            return

        key = (process.pid, process.create_time)
        if (
            key != self.demo_key
            or process.pid <= 1
            or process.pid == os.getpid()
            or process.status in ("Z", "X", "x")
        ):
            return

        if action == "terminate":
            answer = QMessageBox.question(
                self,
                "Confirm Termination",
                f"Terminate {process.name} (PID {process.pid})?",
                QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
                QMessageBox.StandardButton.No,
            )
            if answer != QMessageBox.StandardButton.Yes:
                return

        current = self.process_list.selected_process()
        current_key = (current.pid, current.create_time) if current else None
        if key != self.demo_key or current_key != key:
            self.feedback.emit("Demo process is no longer selected or available.")
            return

        result = self.ACTIONS[action](*key)
        if result["success"]:
            self.feedback.emit(result["message"] + " Waiting for next refresh.")
        else:
            QMessageBox.warning(self, "Process Control Error", result["message"])
