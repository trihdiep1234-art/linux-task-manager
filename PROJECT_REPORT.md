# Linux Task Manager - Project Summary

**Course:** Operating Systems  
**Topic 5:** Build a Linux process manager similar to Windows Task Manager  
**Group:** 4  
**Language:** Python  
**Libraries:** PySide6, psutil  
**Data sources:** Linux `/proc` and psutil

## 1. Implemented features

**Process monitoring (TV1).** The application reads the current process list and displays PID, PPID, name, username, status, CPU utilization, and resident memory (RSS). It uses `psutil` and checks process information from `/proc/[pid]/status`. Information is refreshed periodically, and inaccessible or terminated processes are handled without stopping the whole scan.

**Process control (TV2).** The application can send SIGSTOP (suspend), SIGCONT (resume), and SIGTERM (request termination). Users register a demo PID before enabling these controls. The demonstration script uses `fork()`, `exec()`, and `waitpid()` to illustrate the Linux process lifecycle.

**Desktop interface (TV3).** PySide6 provides a searchable, sortable process table, process details, and periodic refresh. Data collection runs in a worker thread; Qt signals deliver results to the GUI thread. The refresh logic prevents overlapping collection requests.

**System monitoring (TV4).** The CPU and RAM panel shows the current system resource usage. `psutil.cpu_percent(interval=None)` samples system CPU utilization without blocking the GUI. The displayed RAM used is `total - available`. Helper functions read `/proc/stat` and `/proc/meminfo` for comparison with Linux kernel statistics.

**Sample data.** `sample_data/process_snapshot.json` contains synthetic process and system resource data. Run `python main.py --mock` to display this data with process controls disabled.

## 2. Completion status

| Component | Status | Verification |
| --- | --- | --- |
| Process monitoring | Implemented | Core tests passed in the packaging environment. |
| Process control and fork demo | Implemented | Core signal tests passed in the packaging environment. |
| Process table, searching and sorting | Implemented | GUI test cases included; rerun with PySide6 on Ubuntu. |
| CPU/RAM monitoring | Implemented | psutil and `/proc` unit tests passed in the packaging environment. |
| UI refresh and worker integration | Implemented | Qt integration tests included; rerun with PySide6 on Ubuntu. |
| Sample JSON and mock mode | Implemented | Mock data is loaded from the included JSON file. |
| Manual GUI acceptance test | Pending confirmation | Validate startup, search, sorting, refresh, demo signals, and stability on Ubuntu. |

Before restructuring, the team reported **26/26 automated tests passed** on Ubuntu. The simplified final version changes the GUI layout and consolidates tests, so that earlier number is not presented as a new verification result. In the packaging environment, **20 core tests pass**; Qt-dependent tests cannot be executed there because PySide6 is not installed. The final tree contains 35 test cases: 20 non-Qt tests were verified and 15 Qt-dependent tests still need Ubuntu validation. Run the full suite before final submission and record the new result.

The program is a course project, not a replacement for a production task manager. It does not provide a process tree, resource history charts, or a full set of administrative operations. `SIGTERM` is a request and may be ignored; process identifiers can be reused; users cannot control processes without the required permissions.

## 3. Team responsibilities

The following is the **proposed responsibility split for the simplified codebase**. Confirm it with the team before submitting the report. The documentation and final testing are shared tasks, not assignments to TV4 alone.

| Member | Technical responsibilities | Main files |
| --- | --- | --- |
| TV1 - Diệp | Process models, `/proc` parsing, process snapshots and table model | `core/models.py`, `core/proc_reader.py`, `core/process_monitor.py`, `ui/process_table_model.py`, `tests/test_monitor.py` |
| TV2 - Hoa | Safe signals, demo lifecycle, control buttons | `core/process_control.py`, `ui/process_controls.py`, `demo/demo_fork.py`, `tests/test_control.py` |
| TV3 - Nga | Main window, process search and details, background refresh | `main.py`, `ui/main_window.py`, `ui/refresh_worker.py`, `tests/test_gui.py` |
| TV4 - Huyền | System CPU/RAM data, `/proc` cross-check, system panel, system/integration tests | `core/system_monitor.py`, `ui/system_panel.py`, `tests/test_system.py` |
| All members | README, summary report, sample data, integration review and acceptance testing | `README.md`, `PROJECT_REPORT.md`, `sample_data/` |

## 4. Installation, compilation and usage

**Environment.** Use Linux with `/proc`, a graphical desktop and Python 3.10+. On Ubuntu, install `python3-venv` if it is unavailable.

**Install dependencies:**

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
```

**Compilation.** No build or compilation step is necessary because the application is implemented in Python.

**Run live monitoring:**

```bash
python main.py
```

**Run with sample data:**

```bash
python main.py --mock
```

**Run automated tests:**

```bash
python -m unittest discover -s tests -p "test_*.py" -v
```

**Demo process signals:** Start `python demo/demo_fork.py` in a separate terminal, copy its `CHILD_PID` into the application, register the child, and use Suspend, Resume and Terminate. Only use the provided demo process. For CPU/RAM cross-checks run `python -m core.system_monitor`, `free -h`, and inspect `/proc/stat` and `/proc/meminfo`.

## Course concepts demonstrated

- **Chapter 2, OS Services:** Resource accounting and operating-system interfaces.
- **Chapter 3, Processes:** PID/PPID, process state, creation and termination.
- **Chapter 4, Threads and Concurrency:** Keeping a GUI responsive while collecting data in a worker.
- **Chapter 5, CPU Scheduling:** CPU utilization is an observed measurement, not a scheduling algorithm implemented by this project.
- **Chapter 6, Synchronization Tools:** Process lifetime and refresh timing can cause race conditions; the project limits overlapping refreshes and verifies the process identity before sending signals.
- **Chapter 20, The Linux System:** Linux process information, accounting, and the `/proc` interface.

These connections use the course slides as supporting concepts; no custom CPU scheduler or kernel module is implemented.

**References:** Silberschatz, Galvin and Gagne, *Operating System Concepts* (10th edition), Chapters 2, 3, 4, 5, 6 and 20; [proc(5)](https://man7.org/linux/man-pages/man5/proc.5.html); [signal(7)](https://man7.org/linux/man-pages/man7/signal.7.html); [psutil](https://psutil.readthedocs.io/).
