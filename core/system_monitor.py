"""TV4 - Non-blocking system CPU/RAM monitoring on Linux.

The GUI refresh worker calls get_system_stats() every two seconds. psutil is
used for the displayed metrics; /proc helpers provide an OS-level reference
for study and verification without slowing down the GUI refresh.
"""

from __future__ import annotations

import psutil


class SystemMonitor:
    """Keep the CPU sampling baseline between successive refreshes."""

    def __init__(self) -> None:
        self._cpu_sampled = False

    def get_system_stats(self) -> dict[str, float | int | None]:
        """Return system CPU percentage and RAM information.

        CPU is None on the first call because psutil.cpu_percent(interval=None)
        requires two samples. This method never blocks to wait for a sample.
        RAM used is defined as total - available, matching psutil's percent
        definition, and may differ from the 'used' column of `free -h`.
        """
        cpu_sample = psutil.cpu_percent(interval=None)
        memory = psutil.virtual_memory()

        total = int(memory.total)
        available = int(memory.available)
        if total <= 0 or not 0 <= available <= total:
            raise ValueError("Invalid system memory statistics")

        used = total - available
        ram_percent = round(100.0 * used / total, 1)

        if self._cpu_sampled:
            cpu_percent = round(float(cpu_sample), 1)
        else:
            cpu_percent = None
            self._cpu_sampled = True

        return {
            "cpu_percent": cpu_percent,
            "ram_used": used,
            "ram_total": total,
            "ram_percent": ram_percent,
        }


def read_proc_cpu_times(path: str = "/proc/stat") -> tuple[int, int]:
    """Return (idle_ticks, total_ticks) from the aggregate 'cpu' line.

    The first eight CPU time fields are included. 'guest' and 'guest_nice'
    are excluded because their times are already included in 'user'/'nice'.
    iowait is treated as idle for this simple comparison.
    """
    with open(path, "r", encoding="utf-8") as file:
        fields = file.readline().split()

    if len(fields) < 5 or fields[0] != "cpu":
        raise ValueError("Missing aggregate CPU line in /proc/stat")

    try:
        ticks = [int(value) for value in fields[1:9]]
    except ValueError as error:
        raise ValueError("Invalid CPU tick value in /proc/stat") from error

    if any(tick < 0 for tick in ticks):
        raise ValueError("Negative CPU tick value in /proc/stat")

    idle = ticks[3] + (ticks[4] if len(ticks) > 4 else 0)
    return idle, sum(ticks)


def proc_cpu_percent(
    before: tuple[int, int], after: tuple[int, int]
) -> float | None:
    """Calculate CPU utilization from two /proc/stat snapshots.

    Return None when no time has elapsed between readings.
    """
    delta_idle = after[0] - before[0]
    delta_total = after[1] - before[1]
    if delta_total <= 0 or not 0 <= delta_idle <= delta_total:
        return None
    return round(100.0 * (delta_total - delta_idle) / delta_total, 1)


def read_proc_meminfo(path: str = "/proc/meminfo") -> dict[str, int]:
    """Read reference RAM counters from /proc/meminfo, converted to bytes."""
    keys = {"MemTotal", "MemFree", "MemAvailable", "Buffers", "Cached"}
    result: dict[str, int] = {}

    with open(path, "r", encoding="utf-8") as file:
        for line in file:
            key, separator, raw_value = line.partition(":")
            if not separator or key not in keys:
                continue
            parts = raw_value.split()
            if len(parts) != 2 or parts[1] != "kB":
                raise ValueError(f"Invalid {key} entry in /proc/meminfo")
            try:
                value = int(parts[0])
            except ValueError as error:
                raise ValueError(f"Invalid {key} entry in /proc/meminfo") from error
            if value < 0:
                raise ValueError(f"Negative {key} entry in /proc/meminfo")
            result[key] = value * 1024

    if not {"MemTotal", "MemAvailable"}.issubset(result):
        raise ValueError("MemTotal or MemAvailable missing from /proc/meminfo")
    return result


monitor = SystemMonitor()


def get_system_stats() -> dict[str, float | int | None]:
    """Public API consumed by ui.refresh_worker."""
    return monitor.get_system_stats()


if __name__ == "__main__":
    import json
    import time

    print("First sample (CPU not ready):")
    print(json.dumps(get_system_stats(), indent=2))
    time.sleep(1)
    print("Second sample:")
    print(json.dumps(get_system_stats(), indent=2))
    print("Reference /proc/stat ticks:", read_proc_cpu_times())
    print("Reference /proc/meminfo bytes:", read_proc_meminfo())
