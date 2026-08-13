"""
ping_test.py
Wraps the OS-native ping command to test reachability of a host,
and parses out basic latency/packet-loss info where possible.
"""

import platform
import subprocess
import re


def ping(host: str, count: int = 4, timeout: int = 2) -> dict:
    """
    Ping a host and return a summary dict:
        host, success, packets_sent, packets_received,
        packet_loss_pct, avg_latency_ms (best-effort parse), raw_output
    """
    system = platform.system()
    if system == "Windows":
        cmd = ["ping", "-n", str(count), "-w", str(timeout * 1000), host]
    else:
        cmd = ["ping", "-c", str(count), "-W", str(timeout), host]

    try:
        result = subprocess.run(
            cmd, capture_output=True, text=True, timeout=timeout * count + 10
        )
        output = result.stdout
        success = result.returncode == 0

        packet_loss = _parse_packet_loss(output, system)
        avg_latency = _parse_avg_latency(output, system)

        return {
            "host": host,
            "success": success,
            "packet_loss_pct": packet_loss,
            "avg_latency_ms": avg_latency,
            "raw_output": output,
        }
    except (subprocess.SubprocessError, FileNotFoundError, OSError) as e:
        return {
            "host": host,
            "success": False,
            "packet_loss_pct": None,
            "avg_latency_ms": None,
            "raw_output": str(e),
        }


def _parse_packet_loss(output: str, system: str):
    match = re.search(r"(\d+(?:\.\d+)?)%\s*(?:packet\s*)?loss", output, re.IGNORECASE)
    return float(match.group(1)) if match else None


def _parse_avg_latency(output: str, system: str):
    if system == "Windows":
        match = re.search(r"Average = (\d+)ms", output)
    else:
        # Linux/macOS: rtt min/avg/max/mdev = 0.020/0.025/0.030/0.005 ms
        match = re.search(r"=\s*[\d.]+/([\d.]+)/", output)
    return float(match.group(1)) if match else None


if __name__ == "__main__":
    print("Ping Test")
    print("-" * 30)
    result = ping("8.8.8.8", count=3)
    status = "REACHABLE" if result["success"] else "UNREACHABLE"
    print(f"Host: {result['host']} - {status}")
    if result["packet_loss_pct"] is not None:
        print(f"Packet loss: {result['packet_loss_pct']}%")
    if result["avg_latency_ms"] is not None:
        print(f"Average latency: {result['avg_latency_ms']} ms")
