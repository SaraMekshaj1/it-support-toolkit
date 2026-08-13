"""
disk_check.py
Checks disk usage for the system drive (or a given path), flagging
low free space - a common cause of application/print/update failures.
"""

import shutil
import platform

WARNING_THRESHOLD_PCT = 80   # flag as warning if used% >= this
CRITICAL_THRESHOLD_PCT = 90  # flag as critical if used% >= this


def get_disk_usage(path: str = None) -> dict:
    """
    Return disk usage stats for the given path (defaults to the system
    drive: 'C:\\' on Windows, '/' elsewhere).
    """
    if path is None:
        path = "C:\\" if platform.system() == "Windows" else "/"

    try:
        usage = shutil.disk_usage(path)
        total_gb = usage.total / (1024 ** 3)
        used_gb = usage.used / (1024 ** 3)
        free_gb = usage.free / (1024 ** 3)
        used_pct = round((usage.used / usage.total) * 100, 1)

        if used_pct >= CRITICAL_THRESHOLD_PCT:
            status = "CRITICAL"
        elif used_pct >= WARNING_THRESHOLD_PCT:
            status = "WARNING"
        else:
            status = "OK"

        return {
            "path": path,
            "success": True,
            "total_gb": round(total_gb, 1),
            "used_gb": round(used_gb, 1),
            "free_gb": round(free_gb, 1),
            "used_pct": used_pct,
            "status": status,
        }
    except FileNotFoundError:
        return {"path": path, "success": False, "error": f"Path not found: {path}"}


if __name__ == "__main__":
    print("Disk Usage Check")
    print("-" * 30)
    result = get_disk_usage()
    if result["success"]:
        print(f"{result['path']}  {result['used_pct']}% used  "
              f"({result['free_gb']} GB free of {result['total_gb']} GB)  [{result['status']}]")
    else:
        print(result["error"])
