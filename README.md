# Linux Task Manager

A small desktop application for monitoring and controlling Linux processes, developed for the Operating Systems course (Topic 5). The project uses Python, PySide6, `psutil`, and the Linux `/proc` filesystem.

## Features

- List processes with PID, PPID, name, user, status, CPU usage, and resident memory (RSS).
- Search by PID or process name; sort by CPU or memory usage.
- View details of a selected process.
- Update process information and system CPU/RAM statistics about every two seconds.
- Suspend, resume, or request termination of a registered demo process.
- Run a demo with sample JSON data and process controls disabled.

## Requirements

- Linux with `/proc` and a graphical desktop (tested by the team on Ubuntu before the latest UI refactor).
- Python 3.10 or newer.
- Python packages listed in `requirements.txt`.

## Installation

From the project directory, run:

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
```

If `venv` is missing on Ubuntu, install it with `sudo apt install python3-venv`.

This is a Python project; no compilation step is required.

## Running the application

To monitor real processes:

```bash
python main.py
```

To use the included sample data without sending signals:

```bash
python main.py --mock
```

Use the search box to filter processes. Click a column header to sort. Select a row and click **Details** to view information. The CPU and RAM indicators appear above the table.

The initial CPU reading may be unavailable because CPU utilization requires measurements over time.

## Process control demo

Open a terminal and run:

```bash
python demo/demo_fork.py
```

The program prints `CHILD_PID=<number>` and waits for its child process. Keep this terminal open.

In another terminal, run `python main.py`. In the application:

1. Enter the printed child PID and select **Register Demo PID**.
2. Confirm the registration.
3. Select that process in the table.
4. Click **Suspend**, **Resume**, and finally **Terminate**.
5. Check the process status in the table and the message from `demo_fork.py`.

Only test process controls on the demo child. Do not run the application as root to bypass permission checks.

## Testing

Install the dependencies first. Then run:

```bash
python -m unittest discover -s tests -p "test_*.py" -v
```

To inspect system CPU/RAM values and the corresponding `/proc` counters:

```bash
python -m core.system_monitor
free -h
head -n 1 /proc/stat
head -n 5 /proc/meminfo
```

The project includes tests for process monitoring, signals, table filtering/sorting, resource monitoring, and worker integration. The latest reorganized GUI must be checked on Ubuntu with PySide6 installed. See `PROJECT_REPORT.md` for verification status and remaining manual checks.

## Project files

- `core/`: Process data, `/proc` reading, Linux signals, and CPU/RAM monitoring.
- `ui/`: Main window, process table, demo controls, system panel, and refresh worker.
- `demo/`: A safe child-process demonstration.
- `tests/`: Automated tests.
- `sample_data/process_snapshot.json`: Synthetic process and system snapshots used by `--mock`.
- `PROJECT_REPORT.md`: Features, completion status, team responsibilities, and installation/usage summary.

## Notes

CPU usage is sampled over time. System RAM used is calculated as `total - available`, which may differ from the `used` column of `free -h`. Signals may fail when a process has exited or when the user lacks permission. `SIGTERM` requests termination but does not guarantee immediate exit.

## References

- Linux proc(5): https://man7.org/linux/man-pages/man5/proc.5.html
- Linux signal(7): https://man7.org/linux/man-pages/man7/signal.7.html
- psutil: https://psutil.readthedocs.io/
- Qt for Python: https://doc.qt.io/qtforpython-6/
