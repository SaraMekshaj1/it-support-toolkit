"""
system_info.py
Gathers basic system information: OS, version, architecture, and memory.
Uses psutil for memory stats when available, with a pure-stdlib fallback
so the toolkit still runs even if psutil isn't installed.
"""

import platform

try:
    import psutil
    HAS_PSUTIL = True
except ImportError:
    HAS_PSUTIL = False


def get_os_info() -> dict:
    """Return basic OS/platform information."""
    return {
        "system": platform.system(),        # 'Windows', 'Linux', 'Darwin'
        "release": platform.release(),       # e.g. '11', '22.04'
        "version": platform.version(),
        "architecture": platform.machine(),  # e.g. 'AMD64', 'x86_64'
        "processor": platform.processor(),
        "hostname": platform.node(),
    }


def get_memory_info() -> dict:
    """
    Return memory usage info.
    Uses psutil when available for accurate cross-platform stats.
    """
    if HAS_PSUTIL:
        mem = psutil.virtual_memory()
        return {
            "total_gb": round(mem.total / (1024 ** 3), 1),
            "available_gb": round(mem.available / (1024 ** 3), 1),
            "used_pct": mem.percent,
            "source": "psutil",
        }
    return {
        "total_gb": None,
        "available_gb": None,
        "used_pct": None,
        "source": "unavailable (install psutil for memory stats)",
    }


def run_system_info() -> dict:
    return {
        "os": get_os_info(),
        "memory": get_memory_info(),
    }


if __name__ == "__main__":
    info = run_system_info()
    print("System Information")
    print("-" * 30)
    print(f"OS: {info['os']['system']} {info['os']['release']}")
    print(f"Architecture: {info['os']['architecture']}")
    print(f"Hostname: {info['os']['hostname']}")
    mem = info["memory"]
    if mem["total_gb"] is not None:
        print(f"Memory: {mem['available_gb']} GB available of {mem['total_gb']} GB "
              f"({mem['used_pct']}% used)")
    else:
        print(f"Memory: {mem['source']}")
