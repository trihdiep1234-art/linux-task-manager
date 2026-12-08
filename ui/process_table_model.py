
from PySide6.QtCore import (
    Qt,
    QModelIndex,
    QAbstractTableModel,
    QSortFilterProxyModel
)

from core.models import ProcessInfo

# Role riêng để sắp xếp theo giá trị thực
SORT_ROLE = Qt.ItemDataRole.UserRole + 1

STATUS_NAMES = {
    "R": "Running",
    "S": "Sleeping",
    "D": "Disk Sleep",
    "T": "Stopped",
    "t": "Tracing Stop",
    "Z": "Zombie",
    "I": "Idle",
    "X": "Dead"
}

class ProcessTableModel(QAbstractTableModel):

    HEADERS = [
        "PID",
        "PPID",
        "Name",
        "User",
        "Status",
        "CPU (%)",
        "RAM (MB)"
    ]

    def __init__(self, processes=None, parent=None):
        super().__init__(parent)
        self.processes = list(processes or [])

    def rowCount(self, parent=QModelIndex()):
        if parent.isValid():
            return 0

        return len(self.processes)

    def columnCount(self, parent=QModelIndex()):
        if parent.isValid():
            return 0

        return len(self.HEADERS)

    def headerData(
        self,
        section,
        orientation,
        role=Qt.ItemDataRole.DisplayRole
    ):
        if role == Qt.ItemDataRole.DisplayRole:
            if orientation == Qt.Orientation.Horizontal:
                return self.HEADERS[section]

        return None

    def data(self, index, role=Qt.ItemDataRole.DisplayRole):

        if not index.isValid():
            return None

        process = self.processes[index.row()]
        column = index.column()

        # Dữ liệu được định dạng để hiển thị
        if role == Qt.ItemDataRole.DisplayRole:

            cpu_text = (
                "—"
                if process.cpu_percent is None
                else f"{process.cpu_percent:.1f}"
            )

            values = [
                process.pid,
                process.ppid,
                process.name,
                process.username,
                STATUS_NAMES.get(
                    process.status,
                    process.status
                ),
                cpu_text,
                f"{process.rss_bytes / (1024 ** 2):.2f}"
            ]

            return values[column]

        # Giá trị gốc phục vụ sắp xếp
        if role == SORT_ROLE:

            values = [
                process.pid,
                process.ppid,
                process.name.lower(),
                process.username.lower(),
                process.status,
                (
                    -1.0
                    if process.cpu_percent is None
                    else process.cpu_percent
                ),
                process.rss_bytes
            ]

            return values[column]

        # Căn phải các cột chứa số
        if role == Qt.ItemDataRole.TextAlignmentRole:
            if column in (0, 1, 5, 6):
                return (
                    Qt.AlignmentFlag.AlignRight
                    | Qt.AlignmentFlag.AlignVCenter
                )

        return None

    def update_processes(self, processes):
        # Thông báo cho View rằng dữ liệu sẽ thay đổi
        self.beginResetModel()

        self.processes = list(processes)

        self.endResetModel()

    def get_process(self, row):
        if 0 <= row < len(self.processes):
            return self.processes[row]

        return None

    def find_process(self, pid, create_time):
        # Tìm lại tiến trình theo định danh thực tế
        for row, process in enumerate(self.processes):

            if (
                process.pid == pid
                and process.create_time == create_time
            ):
                return row

        return -1

class ProcessFilterModel(QSortFilterProxyModel):

    def __init__(self, parent=None):
        super().__init__(parent)

        self.search_text = ""

        self.setSortRole(SORT_ROLE)
        self.setDynamicSortFilter(True)

    def set_search_text(self, text):
        # Thông báo bắt đầu thay đổi điều kiện lọc
        self.beginFilterChange()

        self.search_text = text.strip().lower()

        # Kết thúc thay đổi và cập nhật các hàng trong bảng
        self.endFilterChange(
            QSortFilterProxyModel.Direction.Rows
    )

    def filterAcceptsRow(self, source_row, source_parent):

        if not self.search_text:
            return True

        process = self.sourceModel().get_process(source_row)

        if process is None:
            return False

        # Tìm kiếm theo PID hoặc tên tiến trình
        return (
            self.search_text in str(process.pid)
            or self.search_text in process.name.lower()
        )