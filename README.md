# Linux Task Manager

A desktop application for monitoring and controlling Linux processes, developed for the Operating Systems course (Topic 5), using Python, PySide6, psutil, and the Linux `/proc` filesystem.

## Features

- Display processes with PID, PPID, name, user, status, CPU usage, and memory usage (RSS).
- Search processes by PID or name; sort by CPU or memory usage.
- View details of selected processes.
- Monitor system CPU and RAM usage, refreshed approximately every two seconds.
- Suspend, resume, and terminate registered demo processes.
- Run in mock mode using sample JSON data, with process controls disabled.

## Requirements

- Linux with `/proc` and a graphical desktop environment.
- Python 3.10 or newer.
- Packages listed in `requirements.txt`.

## Installation

Create and activate a virtual environment:

```bash
python3 -m venv .venv
source .venv/bin/activate
```

Install dependencies:

```bash
python -m pip install -r requirements.txt
```

## Running the Application

**Monitor real processes:**

```bash
python main.py
```

**Run with sample data:**

```bash
python main.py --mock
```

Use the search box to filter processes, click column headers to sort, and select a process before clicking **Details**. CPU and RAM statistics are displayed above the process table.

## Process Control Demo

1. Open a terminal and run:

   ```bash
   python demo/demo_fork.py
   ```

2. Copy the `CHILD_PID` printed by the program.
3. Open another terminal and start the application:

   ```bash
   python main.py
   ```

4. Enter the child PID, click **Register Demo PID**, and confirm.
5. Select the registered process and test **Suspend**, **Resume**, and **Terminate**.

## Testing

Run all automated tests:

```bash
python -m unittest discover -s tests -p "test_*.py" -v
```

To inspect system CPU and memory information:

```bash
python -m core.system_monitor
free -h
head -n 1 /proc/stat
head -n 5 /proc/meminfo
```

The test suite covers process monitoring, process control, table filtering and sorting, system monitoring, and GUI components.

## Project Structure

```text
Linux-Task-Manager/
├── core/           # Process and system monitoring, process control
├── ui/             # Main window and GUI components
├── demo/           # Demo child process
├── tests/          # Automated tests
├── sample_data/    # Sample JSON data
├── main.py         # Application entry point
├── requirements.txt
├── README.md
└── PROJECT_REPORT.md
```

## References

- [Linux proc(5)](https://man7.org/linux/man-pages/man5/proc.5.html)
- [Linux signal(7)](https://man7.org/linux/man-pages/man7/signal.7.html)
- [psutil Documentation](https://psutil.readthedocs.io/)
- [Qt for Python Documentation](https://doc.qt.io/qtforpython-6/)
