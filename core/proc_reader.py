import os
# Direct communication bridge to the Linux Kernel through the /proc virtual filesystem.
# Responsible for raw data retrieval, parsing, and data normalization.
def read_proc_status(pid):
    file_path = f"/proc/{pid}/status"
    data = {}
    try:
        with open(file_path, "r", encoding="utf-8") as file:
            for line in file:
                if ":" in line:
                    key, value = line.split(":", 1)
                    data[key.strip()] = value.strip()
    except (FileNotFoundError, ProcessLookupError, PermissionError, OSError):
        return None
    try:
        name = data.get("Name", "unknown")
        state_text = data.get("State", "?")
        if state_text:
            status = state_text.split()[0]
        else:
            status = "?"
        parsed_pid = int(data.get("Pid", pid))
        ppid = int(data.get("PPid", 0))
        num_threads = int(data.get("Threads", 1))
        rss_bytes = 0
        if "VmRSS" in data:
            rss_text = data["VmRSS"]
            parts = rss_text.split()
            if len(parts) > 0 and parts[0].isdigit():
                rss_kb = int(parts[0])
                rss_bytes = rss_kb * 1024

        return {
            "pid": parsed_pid,
            "ppid": ppid,
            "name": name,
            "status": status,
            "rss_bytes": rss_bytes,
            "num_threads": num_threads,
        }
    except (ValueError, IndexError):
        return None

def verify_against_proc(pid):
    if not os.path.exists(f"/proc/{pid}"):
        return None
    return read_proc_status(pid)