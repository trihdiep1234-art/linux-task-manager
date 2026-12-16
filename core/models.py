import json
from pathlib import Path
from dataclasses import dataclass, asdict
# standard structure for packaging process information from the kernel to the GUI
# test with states S,R,T

@dataclass
class ProcessInfo:  
    pid: int
    create_time: float
    ppid: int
    name: str
    username: str
    status: str
    cpu_percent: float | None
    rss_bytes: int
    num_threads: int

    def to_dict(self):
        return asdict(self)

from dataclasses import dataclass, asdict

@dataclass
class ProcessInfo:
    pid: int
    create_time: float
    ppid: int
    name: str
    username: str
    status: str
    cpu_percent: float | None
    rss_bytes: int
    num_threads: int

    def to_dict(self) -> dict:
        return asdict(self)


def get_mock_processes():
    return [
        ProcessInfo(
            pid=1,
            create_time=1700000000.0,
            ppid=0,
            name="systemd",
            username="root",
            status="S",
            cpu_percent=0.1,
            rss_bytes=12 * 1024 * 1024,
            num_threads=1,
        ),
        ProcessInfo(
            pid=2450,
            create_time=1700000120.5,
            ppid=1820,
            name="python3",
            username="student",
            status="R",
            cpu_percent=14.5,
            rss_bytes=48 * 1024 * 1024,
            num_threads=4,
        ),
        ProcessInfo(
            pid=3102,
            create_time=1700000300.2,
            ppid=2450,
            name="demo_worker",
            username="student",
            status="T",
            cpu_percent=None,
            rss_bytes=8 * 1024 * 1024,
            num_threads=1,
        ),
        ProcessInfo(
            pid=2,
            create_time=1700000000.0,
            ppid=0,
            name="kthreadd",
            username="root",
            status="S",
            cpu_percent=0.0,
            rss_bytes=0,
            num_threads=1,
        ),
        ProcessInfo(
            pid=18,
            create_time=1700000001.1,
            ppid=2,
            name="kworker/0:1-events",
            username="root",
            status="I",
            cpu_percent=0.2,
            rss_bytes=0,
            num_threads=1,
        ),
        ProcessInfo(
            pid=842,
            create_time=1700000015.4,
            ppid=1,
            name="sshd",
            username="root",
            status="S",
            cpu_percent=0.0,
            rss_bytes=6 * 1024 * 1024,
            num_threads=1,
        ),
        ProcessInfo(
            pid=1820,
            create_time=1700000090.0,
            ppid=842,
            name="bash",
            username="student",
            status="S",
            cpu_percent=0.3,
            rss_bytes=5 * 1024 * 1024,
            num_threads=1,
        ),
        ProcessInfo(
            pid=4015,
            create_time=1700000410.8,
            ppid=1820,
            name="vim",
            username="student",
            status="S",
            cpu_percent=0.5,
            rss_bytes=18 * 1024 * 1024,
            num_threads=1,
        ),
        ProcessInfo(
            pid=4120,
            create_time=1700000455.0,
            ppid=1,
            name="postgres",
            username="postgres",
            status="S",
            cpu_percent=3.8,
            rss_bytes=164 * 1024 * 1024,
            num_threads=8,
        ),
        ProcessInfo(
            pid=4388,
            create_time=1700000512.6,
            ppid=1820,
            name="rsync",
            username="student",
            status="D",
            cpu_percent=6.2,
            rss_bytes=22 * 1024 * 1024,
            num_threads=2,
        ),
        ProcessInfo(
            pid=4590,
            create_time=1700000600.9,
            ppid=2450,
            name="orphan_task",
            username="student",
            status="Z",
            cpu_percent=0.0,
            rss_bytes=0,
            num_threads=1,
        ),
        ProcessInfo(
            pid=4812,
            create_time=1700000720.3,
            ppid=1,
            name="clangd",
            username="student",
            status="R",
            cpu_percent=86.4,
            rss_bytes=512 * 1024 * 1024,
            num_threads=16,
        ),
        ProcessInfo(
            pid=5024,
            create_time=1700000805.7,
            ppid=1,
            name="nginx",
            username="www-data",
            status="S",
            cpu_percent=None,
            rss_bytes=14 * 1024 * 1024,
            num_threads=4,
        ),
        ProcessInfo(
            pid=5310,
            create_time=1700000890.4,
            ppid=1,
            name="dockerd",
            username="root",
            status="S",
            cpu_percent=2.1,
            rss_bytes=128 * 1024 * 1024,
            num_threads=12,
        ),
        ProcessInfo(
            pid=5680,
            create_time=1700000950.0,
            ppid=1820,
            name="firefox",
            username="student",
            status="R",
            cpu_percent=34.7,
            rss_bytes=1024 * 1024 * 1024,
            num_threads=42,
        ),
        ProcessInfo(
            pid=6012,
            create_time=1700001020.1,
            ppid=5310,
            name="containerd",
            username="root",
            status="S",
            cpu_percent=1.4,
            rss_bytes=64 * 1024 * 1024,
            num_threads=10,
        ),
        ProcessInfo(
            pid=6245,
            create_time=1700001105.6,
            ppid=1,
            name="cron",
            username="root",
            status="S",
            cpu_percent=0.0,
            rss_bytes=3 * 1024 * 1024,
            num_threads=1,
        ),
        ProcessInfo(
            pid=6510,
            create_time=1700001180.3,
            ppid=1820,
            name="gcc",
            username="student",
            status="R",
            cpu_percent=99.2,
            rss_bytes=256 * 1024 * 1024,
            num_threads=1,
        ),
        ProcessInfo(
            pid=6890,
            create_time=1700001240.9,
            ppid=1820,
            name="sleep",
            username="student",
            status="S",
            cpu_percent=None,
            rss_bytes=1 * 1024 * 1024,
            num_threads=1,
        ),
        ProcessInfo(
            pid=7104,
            create_time=1700001310.0,
            ppid=1,
            name="mysql",
            username="mysql",
            status="D",
            cpu_percent=12.8,
            rss_bytes=768 * 1024 * 1024,
            num_threads=24,
        ),
    ]

def export_mock_snapshot(output_path="sample_data/process_snapshot.json"):
    process_list = []
    for process in get_mock_processes():
        process_list.append(process.to_dict())
    snapshot = {
        "source": "synthetic mock data (not a live machine snapshot)",
        "unit_for_rss_bytes": "byte",
        "processes": process_list,
        "system": {
            "cpu_percent": 32.5,
            "ram_used": 4294967296,
            "ram_total": 8589934592,
            "ram_percent": 50.0,
        },
    }
    with open(output_path, "w", encoding="utf-8") as f:
        json.dump(snapshot, f, indent=2)
    print("Exported", len(process_list), "mock processes to", output_path)

if __name__ == "__main__":
    export_mock_snapshot()