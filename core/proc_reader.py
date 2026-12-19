# Direct communication bridge to the Linux Kernel through the /proc virtual filesystem.
# Responsible for raw data retrieval, parsing, and data normalization.
def read_proc_status(pid):
    if type(pid) != int or pid <= 0:
        return None

    data = {}
    try:
        with open(f"/proc/{pid}/status", "r", encoding="utf-8") as file:
            for line in file:
                if ":" in line:
                    key, value = line.split(":", 1)
                    data[key.strip()] = value.strip()
    except OSError:
        return None

    required = ["Name", "State", "Pid", "PPid", "Threads"]
    for key in required:
        if key not in data or data[key] == "":
            return None

    try:
        parsed_pid = int(data["Pid"])
        if parsed_pid != pid:
            return None

        rss_bytes = 0
        if "VmRSS" in data:
            parts = data["VmRSS"].split()
            if len(parts) < 2 or not parts[0].isdigit() or parts[1] != "kB":
                return None
            rss_bytes = int(parts[0]) * 1024

        return {
            "pid": parsed_pid,
            "ppid": int(data["PPid"]),
            "name": data["Name"],
            "status": data["State"].split()[0],
            "rss_bytes": rss_bytes,
            "num_threads": int(data["Threads"]),
        }
    except (ValueError, IndexError):
        return None

def verify_against_proc(pid):
    return read_proc_status(pid)