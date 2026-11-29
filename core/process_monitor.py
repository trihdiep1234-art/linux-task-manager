import time
import psutil
from core.models import ProcessInfo
from core.proc_reader import read_proc_status
# Combine two data sources: /proc/[pid]/status provides process identification and status information.
# psutil calculates CPU% and maps usernames.
class ProcessMonitor:
    def __init__(self):
        self.saved_processes = {}

    def get_processes(self):
        result = []
        current_keys = set()

        for proc in psutil.process_iter(["pid", "create_time", "username"]):
            try:
                pid = proc.info["pid"]
                create_time = proc.info["create_time"]
                if pid is None or create_time is None:
                    continue
                proc_data = read_proc_status(pid)
                if proc_data is None:
                    continue
                key = (pid, create_time)
                current_keys.add(key)
                if key in self.saved_processes:
                    old_proc = self.saved_processes[key]
                    cpu_percent = round(old_proc.cpu_percent(interval=None), 1)
                else:
                    proc.cpu_percent(interval=None)
                    self.saved_processes[key] = proc
                    cpu_percent = None
                username = proc.info.get("username")
                if not username:
                    username = "unknown"

                info = ProcessInfo(
                    pid=int(proc_data["pid"]),
                    create_time=float(create_time),
                    ppid=int(proc_data["ppid"]),
                    name=str(proc_data["name"]),
                    username=str(username),
                    status=str(proc_data["status"]),
                    cpu_percent=cpu_percent,
                    rss_bytes=int(proc_data["rss_bytes"]),
                    num_threads=int(proc_data["num_threads"]),
                )
                result.append(info)
            except (psutil.NoSuchProcess, psutil.AccessDenied, psutil.ZombieProcess):
                continue

        for key in list(self.saved_processes.keys()):
            if key not in current_keys:
                del self.saved_processes[key]

        return result
monitor = ProcessMonitor()

def get_processes():
    return monitor.get_processes()

def get_cpu_value(proc):
    if proc.cpu_percent is None:
        return -1.0
    return proc.cpu_percent

if __name__ == "__main__":
    print("Lan quet 1:")
    first_batch = get_processes()
    print(f"Tong so tien trinh: {len(first_batch)}")
    for p in first_batch[:5]:
        print(p)

    time.sleep(2)

    print("\nLan quet 2:")
    second_batch = get_processes()
    top_cpu = sorted(second_batch, key=get_cpu_value, reverse=True)[:5]
    for p in top_cpu:
        print(p)