"""
main.py
IT Support Toolkit - runs a sequence of common first-line troubleshooting
checks (network, DNS, ping, system info, disk usage) and prints a clean
diagnostic summary, similar to what a helpdesk technician would run when
starting to triage a "my computer / network isn't working" ticket.

Run with: python main.py
"""

from network_check import run_network_check, ping_host
from dns_lookup import run_dns_check
from ping_test import ping
from system_info import run_system_info
from disk_check import get_disk_usage


def check_mark(ok: bool) -> str:
    return "[✓]" if ok else "[✗]"


def main():
    print("IT SUPPORT TOOLKIT")
    print("=" * 30)
    print()

    # 1. Network connectivity
    net = run_network_check()
    print(f"{check_mark(net['adapter_detected'])} Network adapter detected")
    print(f"{check_mark(net['gateway_reachable'])} Gateway reachable"
          + (f" ({net['gateway']})" if net["gateway"] else ""))
    print(f"{check_mark(net['internet_reachable'])} Internet connectivity")
    print()

    # 2. DNS resolution
    dns = run_dns_check()
    print(f"{check_mark(dns['success'])} DNS lookup ({dns['target']})"
          + (f" -> {dns['ip_address']}" if dns["success"] else f" - {dns['error']}"))
    print()

    # 3. Ping test
    ping_result = ping("8.8.8.8", count=3)
    ping_ok = ping_result["success"]
    latency = f", avg {ping_result['avg_latency_ms']} ms" if ping_result["avg_latency_ms"] else ""
    print(f"{check_mark(ping_ok)} Ping 8.8.8.8{latency}")
    print()

    # 4. System information
    sysinfo = run_system_info()
    os_info = sysinfo["os"]
    mem_info = sysinfo["memory"]
    print("System:")
    print(f"  {os_info['system']} {os_info['release']} ({os_info['architecture']})")
    if mem_info["total_gb"] is not None:
        print(f"  Memory: {mem_info['available_gb']} GB available of {mem_info['total_gb']} GB "
              f"({mem_info['used_pct']}% used)")
    else:
        print(f"  Memory: {mem_info['source']}")
    print()

    # 5. Disk usage
    disk = get_disk_usage()
    print("Disk:")
    if disk["success"]:
        print(f"  {disk['path']} {disk['used_pct']}% used "
              f"({disk['free_gb']} GB free of {disk['total_gb']} GB) [{disk['status']}]")
    else:
        print(f"  {disk['error']}")
    print()

    print("=" * 30)
    print("Diagnostic check complete.")


if __name__ == "__main__":
    main()
