# Server Health Check (Python CLI)

Production-ready server health check CLI for Linux servers.
Checks CPU / Memory / Disk usage with thresholds, exit codes and JSON output.

## Features
- CPU / Memory / Disk checks (psutil)
- Configurable thresholds
- JSON or text output
- Exit codes for cron/CI usage
  - 0 = OK
  - 2 = WARN (threshold exceeded)
  - 3 = ERROR

## Requirements
- Python 3.10+
- Linux (recommended)

## Install
```bash
pip install -r requirements.txt
