"""
network_check.py
Checks basic network connectivity: whether a network interface is up,
and whether the default gateway / internet is reachable.
"""

import socket
import subprocess
import platform
import re


def has_active_network_adapter() -> bool:
    """
    Return True if the machine has at least one non-loopback network
    interface with an assigned IP address.
    """
    try:
        hostname = socket.gethostname()
        ip = socket.gethostbyname(hostname)
        return not ip.startswith("127.")
    except socket.gaierror:
        # Fallback: try opening a UDP socket to a public IP (does not send data)
        try:
            s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
            s.connect(("8.8.8.8", 80))
            s.close()
            return True
        except OSError:
            return False


def get_default_gateway() -> str:
    """
    Best-effort lookup of the default gateway IP address.
    Works on Windows, Linux, and macOS using OS-native commands.
    Returns an empty string if it cannot be determined.
    """
    system = platform.system()
    try:
        if system == "Windows":
            output = subprocess.run(
                ["ipconfig"], capture_output=True, text=True, timeout=5
            ).stdout
            # "Default Gateway" line sometimes has the IP on the same line,
            # and sometimes the IPv4 address is on the following line (if an
            # IPv6 gateway is listed first). Search both cases.
            lines = output.splitlines()
            for i, line in enumerate(lines):
                if "Default Gateway" in line:
                    # Try same line first
                    match = re.search(r":\s*([\d]{1,3}(?:\.[\d]{1,3}){3})", line)
                    if match:
                        return match.group(1)
                    # Otherwise check the next couple of lines (IPv6 gateway
                    # often listed before the IPv4 one)
                    for next_line in lines[i + 1:i + 3]:
                        match = re.search(r"([\d]{1,3}(?:\.[\d]{1,3}){3})", next_line)
                        if match:
                            return match.group(1)
                    break
            return ""
        elif system == "Darwin":
            output = subprocess.run(
                ["route", "-n", "get", "default"], capture_output=True, text=True, timeout=5
            ).stdout
            match = re.search(r"gateway: ([\d.]+)", output)
            return match.group(1) if match else ""
        else:  # Linux
            output = subprocess.run(
                ["ip", "route"], capture_output=True, text=True, timeout=5
            ).stdout
            match = re.search(r"default via ([\d.]+)", output)
            return match.group(1) if match else ""
    except (subprocess.SubprocessError, FileNotFoundError, OSError):
        return ""


def is_gateway_reachable() -> bool:
    """Ping the default gateway to check local network reachability."""
    gateway = get_default_gateway()
    if not gateway:
        return False
    return ping_host(gateway, count=1)


def is_internet_reachable(host="8.8.8.8", port=53, timeout=3) -> bool:
    """
    Check internet connectivity by attempting a TCP connection to a
    well-known public DNS server (Google DNS on port 53), without
    relying on ICMP (which is sometimes blocked by firewalls).
    """
    try:
        socket.setdefaulttimeout(timeout)
        s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        s.connect((host, port))
        s.close()
        return True
    except OSError:
        return False


def ping_host(host: str, count: int = 2, timeout: int = 2) -> bool:
    """
    Ping a host using the OS-native ping command.
    Returns True if the host responded to at least one packet.
    """
    system = platform.system()
    if system == "Windows":
        cmd = ["ping", "-n", str(count), "-w", str(timeout * 1000), host]
    else:
        cmd = ["ping", "-c", str(count), "-W", str(timeout), host]

    try:
        result = subprocess.run(cmd, capture_output=True, text=True, timeout=timeout * count + 5)
        return result.returncode == 0
    except (subprocess.SubprocessError, FileNotFoundError, OSError):
        return False


def run_network_check() -> dict:
    """Run the full connectivity check sequence and return a results dict."""
    adapter_ok = has_active_network_adapter()
    gateway = get_default_gateway()
    gateway_ok = is_gateway_reachable() if gateway else False
    internet_ok = is_internet_reachable()

    return {
        "adapter_detected": adapter_ok,
        "gateway": gateway,
        "gateway_reachable": gateway_ok,
        "internet_reachable": internet_ok,
    }


if __name__ == "__main__":
    results = run_network_check()
    print("Network Connectivity Check")
    print("-" * 30)
    print(f"Adapter detected:    {'YES' if results['adapter_detected'] else 'NO'}")
    print(f"Default gateway:     {results['gateway'] or 'Not found'}")
    print(f"Gateway reachable:   {'YES' if results['gateway_reachable'] else 'NO'}")
    print(f"Internet reachable:  {'YES' if results['internet_reachable'] else 'NO'}")
