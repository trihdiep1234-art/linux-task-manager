import time

from core.system_monitor import (
    get_system_stats,
    read_proc_cpu_times,
    read_proc_meminfo,
    proc_cpu_percent,
)


def main():
    cpu_before = read_proc_cpu_times()

    get_system_stats()
    time.sleep(1)

    cpu_after = read_proc_cpu_times()
    stats = get_system_stats()
    memory = read_proc_meminfo()

    print("CPU (psutil):", stats["cpu_percent"], "%")

    print(
        "CPU (/proc/stat):",
        proc_cpu_percent(cpu_before, cpu_after),
        "%",
    )

    print("RAM used:", round(stats["ram_used"] / 1024**3, 2), "GiB")
    print("RAM total:", round(stats["ram_total"] / 1024**3, 2), "GiB")
    print("RAM percent:", stats["ram_percent"], "%")

    print("MemTotal (/proc):", memory["MemTotal"])
    print("MemAvailable (/proc):", memory["MemAvailable"])


if __name__ == "__main__":
    main()