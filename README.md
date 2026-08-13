# IT Support Toolkit

A small Python command-line toolkit that automates the first-line
troubleshooting checks a helpdesk technician runs when triaging a
"my computer / network isn't working" ticket: network connectivity,
DNS resolution, ping/latency, system information, and disk usage.

Each check is a standalone, single-responsibility script that can be run
on its own or imported and orchestrated by `main.py` — mirroring how
real diagnostic tooling is often structured (small composable checks
rather than one monolithic script).

## What it checks

| Check | Script | What it tells you |
|-------|--------|--------------------|
| Network connectivity | `network_check.py` | Is there an active network adapter? Is the default gateway reachable? Is the internet reachable? |
| DNS resolution | `dns_lookup.py` | Can hostnames be resolved to IP addresses? (A very common root cause of "I can't access X.") |
| Ping / latency | `ping_test.py` | Is a host reachable, and what's the packet loss / average latency? |
| System information | `system_info.py` | OS, version, architecture, hostname, memory usage |
| Disk usage | `disk_check.py` | Free space on the system drive, flagged OK / WARNING / CRITICAL |

## Troubleshooting Sequence

```
Network Connectivity Check
        ↓
DNS Resolution
        ↓
Ping
        ↓
System Information
        ↓
Disk Usage
```

This mirrors a logical first-line triage order: confirm the machine has
network connectivity, then confirm name resolution works, then confirm
a real host is reachable, then check the health of the machine itself
(memory, disk) in case the problem isn't network-related at all.

## Example Output

```
python main.py
```

```
IT SUPPORT TOOLKIT
==================

[✓] Network adapter detected
[✓] Gateway reachable (192.168.1.1)
[✓] Internet connectivity

[✓] DNS lookup (google.com) -> 142.250.premium.100

[✓] Ping 8.8.8.8, avg 14.2 ms

System:
  Windows 11 (AMD64)
  Memory: 12.0 GB available of 16.0 GB (25.0% used)

Disk:
  C:\ 72.0% used (45.0 GB free of 256.0 GB) [WARNING]

==============================
Diagnostic check complete.
```

Each script is also runnable on its own, e.g.:

```bash
python dns_lookup.py
python disk_check.py
```

## Project Structure

```
it-support-toolkit/
│
├── network_check.py   # Adapter / gateway / internet connectivity
├── dns_lookup.py       # DNS resolution checks
├── ping_test.py         # Ping + latency / packet loss
├── system_info.py        # OS, architecture, memory
├── disk_check.py          # Disk usage with OK/WARNING/CRITICAL thresholds
├── main.py                 # Orchestrates all checks into one report
├── requirements.txt
└── README.md
```

## Getting Started

```bash
git clone https://github.com/SaraMekshaj1/it-support-toolkit.git
cd it-support-toolkit
pip install -r requirements.txt
python main.py
```

`psutil` is used for accurate cross-platform memory stats; if it isn't
installed, `system_info.py` still runs and reports OS/architecture info,
just without memory figures.

## Design Notes

- **Cross-platform**: Windows, Linux, and macOS are all handled (ping
  flags, gateway lookup commands, and default disk path all branch on
  `platform.system()`).
- **Graceful degradation**: if a command isn't available or a lookup
  fails, the toolkit reports a clear `[✗]` / error rather than crashing.
- **No external services required** beyond the target hosts being
  checked (defaults to Google's public DNS `8.8.8.8` and `google.com`).

## Tech Stack

- **Python 3** (standard library: `socket`, `subprocess`, `platform`, `shutil`)
- **psutil** for memory statistics

## Possible Extensions

- Export results to a JSON/CSV report for ticket attachments
- Add a `--host` flag to target a specific server instead of defaults
- Wrap results into a ticket automatically in the
  [IT Helpdesk & Ticket Management System](https://github.com/<your-username>/it-helpdesk-system)
  project, e.g. auto-attaching diagnostic output to a new incident

## Author

Built as a portfolio project to demonstrate practical IT support /
troubleshooting automation skills in Python.
