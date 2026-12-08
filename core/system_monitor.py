import psutil

class SystemMonitor:
    def __init__(self):
        self.cpu_ready = False

    def get_system_stats(self):
        cpu = psutil.cpu_percent(interval=None)
        memory = psutil.virtual_memory()

        total = int(memory.total)
        available = int(memory.available)

        if total <= 0 or not 0 <= available <= total:
            raise ValueError("Invalid system memory statistics")

        used = total - available
        cpu_percent = round(float(cpu), 1) if self.cpu_ready else None

        self.cpu_ready = True

        return {
            "cpu_percent": cpu_percent,
            "ram_used": used,
            "ram_total": total,
            "ram_percent": round(used / total * 100, 1),
        }


monitor = SystemMonitor()


def get_system_stats():
    return monitor.get_system_stats()


def read_proc_cpu_times(path="/proc/stat"):
    with open(path, encoding="utf-8") as file:
        parts = file.readline().split()

    if not parts or parts[0] != "cpu" or len(parts) < 5:
        raise ValueError("Invalid /proc/stat CPU line")

    ticks = [int(value) for value in parts[1:9]]

    idle = ticks[3] + (ticks[4] if len(ticks) > 4 else 0)

    return idle, sum(ticks)


def proc_cpu_percent(before, after):
    idle_delta = after[0] - before[0]
    total_delta = after[1] - before[1]

    if total_delta <= 0 or not 0 <= idle_delta <= total_delta:
        return None

    return round(100 * (1 - idle_delta / total_delta), 1)


def read_proc_meminfo(path="/proc/meminfo"):
    result = {}

    with open(path, encoding="utf-8") as file:
        for line in file:
            key, _, value = line.partition(":")

            if key not in {
                "MemTotal",
                "MemAvailable",
                "MemFree",
                "Buffers",
                "Cached",
            }:
                continue

            amount, unit = value.split()

            if unit != "kB":
                raise ValueError(f"Invalid memory unit: {unit}")

            result[key] = int(amount) * 1024

    if "MemTotal" not in result or "MemAvailable" not in result:
        raise ValueError("Missing MemTotal or MemAvailable")

    return result