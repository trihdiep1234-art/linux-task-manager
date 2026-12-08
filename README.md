# Linux Task Manager

Linux Task Manager is a desktop application for monitoring and managing processes on Linux. It is developed in Python using PySide6 for the interface, `psutil` for system information, and Linux `/proc` files for additional process and resource data.

This project was built for the Operating Systems course, Topic 5: **Build a Linux process manager similar to Windows Task Manager**.

## 1. Features

- View running processes with PID, PPID, name, user, status, CPU usage, and memory usage (RSS).
- Search for processes by PID or name.
- Sort processes by CPU or memory usage.
- View details of a selected process.
- Refresh process information and system statistics approximately every 2 seconds.
- Monitor total CPU and RAM usage with progress bars.
- Suspend, resume, and terminate a registered demo process.
- Read information from `/proc/[pid]/status`, `/proc/stat`, and `/proc/meminfo` to understand how Linux reports process and resource information.

## 2. Requirements

- Ubuntu or another Linux distribution with `/proc` and a desktop environment.
- Python 3.10 or later.
- `psutil` and `PySide6` (listed in `requirements.txt`).

No compilation is required because the application is written in Python.

## 3. Installation

Open a terminal in the project root directory.

On Ubuntu, install Python's virtual environment tools if needed:

```bash
sudo apt install python3-venv python3-pip
```

Create and activate a virtual environment, then install dependencies:

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
```

Start the application with live process data:

```bash
python main.py
```

To run the interface with sample data and process controls disabled:

```bash
python main.py --mock
```

Close the application window to exit. Run `deactivate` to leave the virtual environment.

## 4. How to Use

1. **View processes:** The process table appears when the application starts. It updates automatically, or you can click **Refresh**.
2. **Search:** Enter a PID or part of a process name in the search box.
3. **Sort:** Click the CPU or memory column header.
4. **View details:** Select a process and click **Details**.
5. **Monitor resources:** Check the CPU and memory indicators at the top of the window.

The first CPU reading may be unavailable because CPU usage is calculated from measurements taken over time.

### Process Control Demo

For safety, use Suspend, Resume, and Terminate only on a demo process created by this project.

In the first terminal, run:

```bash
python demo/demo_fork.py
```

The script prints a value such as `CHILD_PID=12345`. Keep this terminal open.

In a second terminal, activate the virtual environment and start the application:

```bash
source .venv/bin/activate
python main.py
```

In the application:

1. Enter the printed `CHILD_PID` in the demo PID field.
2. Click **Register Demo PID** and confirm the registration.
3. Find and select that process in the table.
4. Click **Suspend**, then **Resume**, and finally **Terminate**.
5. Check the process status in the table and the output in the first terminal.

Do not use root privileges or control system processes during the demo.

## 5. Testing

Run all automated tests from the project root directory:

```bash
python -m unittest discover -s tests -p "test_*.py" -v
```

The team reported **26 passing tests**, covering process monitoring, process control, the process table, system monitoring, and worker integration. These results do not replace manual testing of GUI interactions.

To compare CPU and memory statistics with Linux `/proc` data, run:

```bash
python -m demo.check_system_stats
free -h
head -n 1 /proc/stat
head -n 5 /proc/meminfo
```

CPU and memory values may differ slightly between tools because they are sampled at different times or use different memory definitions.

Before submission, manually verify searching, sorting, process creation and removal, Suspend/Resume/Terminate, and GUI stability. Record the results in `docs/test_results.md`.

## 6. Project Structure

```text
linux-task-manager/
├── main.py                  Application entry point
├── requirements.txt         Python dependencies
├── core/                    Process and system monitoring, process control
├── ui/                      PySide6 interface and refresh worker
├── demo/                    Demo process and system statistics script
├── tests/                   Unit and integration tests
├── sample_data/             Sample JSON data
└── docs/                    Architecture, test results, project report
```

Additional documents:

- `docs/architecture.md`: Application architecture and data flow.
- `docs/test_results.md`: Automated test results and manual test checklist.
- `docs/PROJECT_REPORT.md`: Features, completion status, and team responsibilities.
- `sample_data/`: Example data used for demonstration, not collected from a user's computer.

## 7. Notes

- Some processes may end while their information is being read, or their information may be restricted by permissions.
- `SIGTERM` requests process termination but does not guarantee immediate exit.
- The system memory used value is calculated as `total - available`. It may differ from the `used` column shown by `free -h`.
- Demo mode uses sample process and resource data; real process control is disabled.

## 8. References

- Linux proc(5): https://man7.org/linux/man-pages/man5/proc.5.html
- Linux signal(7): https://man7.org/linux/man-pages/man7/signal.7.html
- psutil documentation: https://psutil.readthedocs.io/
- PySide6 documentation: https://doc.qt.io/qtforpython-6/
