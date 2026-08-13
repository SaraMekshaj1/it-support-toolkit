"""
dns_lookup.py
Performs DNS resolution checks - a common first troubleshooting step
when a user reports "I can't access X website/application."
"""

import socket


def resolve_hostname(hostname: str) -> dict:
    """
    Resolve a hostname to an IP address.

    Returns a dict with:
        success: bool
        hostname: str
        ip_address: str or None
        error: str or None
    """
    try:
        ip = socket.gethostbyname(hostname)
        return {"success": True, "hostname": hostname, "ip_address": ip, "error": None}
    except socket.gaierror as e:
        return {"success": False, "hostname": hostname, "ip_address": None, "error": str(e)}


def check_common_hosts(hosts=None) -> list:
    """
    Run DNS resolution against a list of common/reliable hosts to verify
    DNS resolution is generally working (not just for one specific site).
    """
    if hosts is None:
        hosts = ["google.com", "cloudflare.com", "microsoft.com"]
    return [resolve_hostname(h) for h in hosts]


def run_dns_check(target_host="google.com") -> dict:
    """
    Run a DNS check against a target host and return a summary.
    A single successful resolution is treated as 'DNS is working'.
    """
    result = resolve_hostname(target_host)
    return {
        "target": target_host,
        "success": result["success"],
        "ip_address": result["ip_address"],
        "error": result["error"],
    }


if __name__ == "__main__":
    print("DNS Resolution Check")
    print("-" * 30)
    result = run_dns_check()
    if result["success"]:
        print(f"{result['target']} resolved to {result['ip_address']}")
    else:
        print(f"Failed to resolve {result['target']}: {result['error']}")
