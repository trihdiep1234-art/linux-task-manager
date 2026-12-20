# Linux Task Manager – Project Summary Report

**Course:** Operating Systems  
**Topic:** Linux Process Management Application  
**Group:** 04  
**Language:** Python  
**Libraries:** PySide6, psutil  
**Platform:** Ubuntu Linux

## 1. Implemented Features

Linux Task Manager is a desktop application for monitoring and managing Linux processes. It uses psutil and the Linux `/proc` filesystem for data collection, with PySide6 providing the graphical interface.

| Feature | Description |
|---|---|
| Process Monitoring | Displays PID, PPID, name, user, state, CPU%, and RSS memory. |
| Process Control | Suspends, resumes, and requests termination of registered demo processes using Linux signals. |
| System Monitoring | Displays system-wide CPU and RAM utilization. |
| Search and Sorting | Filters processes by PID/name and sorts table columns. |
| Process Details | Displays information about the selected process. |
| Auto Refresh | Updates data approximately every 2 seconds using QTimer and a background worker. |
| Process Demo | Demonstrates `fork()`, `exec()`, and `waitpid()`. |
| Mock Mode | Loads predefined data from a JSON file. |

System CPU utilization is obtained using `psutil.cpu_percent(interval=None)`. RAM statistics are retrieved using `psutil.virtual_memory()`.

- **RAM used = RAM total − RAM available**
- **RAM usage (%) = RAM used / RAM total × 100**

The application also reads `/proc/stat` and `/proc/meminfo` for comparison with Linux system statistics.

## 2. Completion Status

| Component | Status |
|---|---|
| Process Monitoring | Implemented |
| Process Control | Implemented |
| System Monitoring | Implemented |
| GUI, Search, Sorting | Implemented |
| Auto Refresh and Worker | Implemented |
| Process Demo and Mock Mode | Implemented |
| Automated Testing | 35 test cases included |

The main features have been implemented. Automated testing covers process monitoring, process control, system statistics, and GUI components. Final test results should be confirmed on Ubuntu before submission.

**Limitations:** Process-tree visualization, historical resource charts, and advanced administrative features are not included.

## 3. Team Responsibilities

| Member | Responsibilities | Main Files |
|---|---|---|
| **Trịnh Thị Bích Diệp** | Process data collection, `/proc` parsing, data models, and table representation. | `models.py`, `proc_reader.py`, `process_monitor.py`, `process_table_model.py`, `test_monitor.py` |
| **Bùi Quỳnh Hoa** | Process control, Linux signals, process lifecycle demonstration, and testing. | `process_control.py`, `process_controls.py`, `demo_fork.py`, `test_control.py` |
| **Hoàng Thị Phương Nga** | Main GUI, search, sorting, process details, QTimer/QThread coordination, and integration. | `main.py`, `main_window.py`, `test_gui.py` |
| **Trần Ngọc Huyền** | System CPU/RAM monitoring, `/proc` verification, background data collection, and testing. | `system_monitor.py`, `system_panel.py`, `refresh_worker.py`, `test_system.py` |

All members contribute to documentation, integration testing, and final demonstration.

## 4. Installation and Usage

**Requirements:** Ubuntu Linux, Python 3.10+, pip, and Python virtual environment support.

### Installation

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

No compilation is required because the application is written in Python.

### Execution

Run with real system data:

```bash
python main.py
```

Run with sample data:

```bash
python main.py --mock
```

### Process Control Demo

Run the demonstration script in a separate terminal:

```bash
python demo/demo_fork.py
```

Register the displayed `CHILD_PID` in the application, select the corresponding process, and use **Suspend**, **Resume**, or **Terminate**.

### Testing

```bash
python -m unittest discover -s tests -p "test_*.py" -v
```

For detailed instructions, refer to [README.md](README.md).