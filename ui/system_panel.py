"""System CPU and memory panel maintained by TV4."""

from PySide6.QtCore import Slot
from PySide6.QtWidgets import QGroupBox, QHBoxLayout, QLabel, QProgressBar, QVBoxLayout


class SystemPanel(QGroupBox):
    def __init__(self, parent=None):
        super().__init__("System Resources", parent)

        layout = QHBoxLayout(self)
        self.cpu_label, self.cpu_bar = self._add_metric(layout, "CPU Usage")
        self.ram_label, self.ram_bar = self._add_metric(layout, "Memory")

    @staticmethod
    def _add_metric(parent_layout, title):
        layout = QVBoxLayout()
        label = QLabel(f"{title}: —")
        bar = QProgressBar()
        bar.setRange(0, 100)
        bar.setFormat("—")
        layout.addWidget(label)
        layout.addWidget(bar)
        parent_layout.addLayout(layout)
        return label, bar

    @Slot(object)
    def update_stats(self, stats):
        if stats is None:
            self.cpu_label.setText("CPU Usage: Unavailable")
            self.ram_label.setText("Memory: Unavailable")
            for bar in (self.cpu_bar, self.ram_bar):
                bar.setValue(0)
                bar.setFormat("—")
            return

        cpu = stats["cpu_percent"]
        if cpu is None:
            self.cpu_label.setText("CPU Usage: —")
            self.cpu_bar.setValue(0)
            self.cpu_bar.setFormat("—")
        else:
            self.cpu_label.setText(f"CPU Usage: {cpu:.1f}%")
            self.cpu_bar.setValue(round(cpu))
            self.cpu_bar.setFormat(f"{cpu:.1f}%")

        used = stats["ram_used"] / 1024**3
        total = stats["ram_total"] / 1024**3
        percent = stats["ram_percent"]
        self.ram_label.setText(f"Memory: {used:.2f} / {total:.2f} GiB")
        self.ram_bar.setValue(round(percent))
        self.ram_bar.setFormat("%p%")
