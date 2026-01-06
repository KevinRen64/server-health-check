from __future__ import annotations

import argparse
import logging
import socket
from typing import Dict

from . import __version__
from .checks import run_checks
from .output import results_to_dict, format_text, format_json
from .utils import utc_now_iso

EXIT_OK = 0
EXIT_WARN = 2
EXIT_ERROR = 3


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(
        prog="server-health",
        description="Production-ready server health check CLI (CPU / Memory / Disk).",
    )

    p.add_argument("--version", action="version", version=f"%(prog)s {__version__}")

    checks = p.add_argument_group("checks")
    checks.add_argument("--cpu", action="store_true", help="Check CPU usage percent.")
    checks.add_argument("--mem", action="store_true", help="Check memory usage percent.")
    checks.add_argument("--disk", action="store_true", help="Check disk usage percent.")
    checks.add_argument("--all", action="store_true", help="Run all checks (default).")

    cfg = p.add_argument_group("thresholds")
    cfg.add_argument("--cpu-threshold", type=float, default=85.0, help="CPU warn threshold percent (default: 85).")
    cfg.add_argument("--mem-threshold", type=float, default=85.0, help="Memory warn threshold percent (default: 85).")
    cfg.add_argument("--disk-threshold", type=float, default=85.0, help="Disk warn threshold percent (default: 85).")
    cfg.add_argument("--disk-path", type=str, default="/", help="Disk path to check (default: /).")
    cfg.add_argument("--cpu-interval", type=float, default=0.4, help="CPU sample interval seconds (default: 0.4).")

    out = p.add_argument_group("output")
    out.add_argument("--format", choices=["text", "json"], default="text", help="Output format (text|json).")
    out.add_argument("--quiet", action="store_true", help="Only print output (no logs).")
    out.add_argument("--log-level", choices=["DEBUG", "INFO", "WARNING", "ERROR"], default="INFO", help="Log level.")

    return p


def decide_checks(args: argparse.Namespace) -> tuple[bool, bool, bool]:
    if args.all or (not args.cpu and not args.mem and not args.disk):
        return True, True, True
    return args.cpu, args.mem, args.disk


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)

    # quiet = 不输出日志（但不影响最终 print 的结果）
    if not args.quiet:
        logging.basicConfig(
            level=getattr(logging, args.log_level),
            format="%(asctime)s %(levelname)s %(message)s",
        )
        logging.info("server-health starting (version=%s)", __version__)

    try:
        do_cpu, do_mem, do_disk = decide_checks(args)

        thresholds: Dict[str, float] = {
            "cpu": args.cpu_threshold,
            "mem": args.mem_threshold,
            "disk": args.disk_threshold,
        }

        results = run_checks(
            do_cpu=do_cpu,
            do_mem=do_mem,
            do_disk=do_disk,
            thresholds=thresholds,
            disk_path=args.disk_path,
            cpu_interval=args.cpu_interval,
        )

        payload = results_to_dict(results)
        payload["meta"] = {
            "host": socket.gethostname(),
            "timestamp_utc": utc_now_iso(),
            "exit_code_meaning": {"0": "OK", "2": "WARN", "3": "ERROR"},
        }

        has_error = any(r.status == "ERROR" for r in results)
        has_warn = any(r.status == "WARN" for r in results)

        if args.format == "json":
            print(format_json(payload))
        else:
            print(format_text(results))

        if has_error:
            return EXIT_ERROR
        if has_warn:
            return EXIT_WARN
        return EXIT_OK

    except Exception as e:
        # Tool should fail gracefully for cron/CI
        if not args.quiet:
            logging.exception("Unhandled error: %s", e)

        if args.format == "json":
            print(
                format_json(
                    {
                        "error": str(e),
                        "meta": {"timestamp_utc": utc_now_iso(), "exit_code": EXIT_ERROR},
                    }
                )
            )
        else:
            # text 模式也要给出输出，避免 cron 里啥都看不到
            print(f"ERROR: {e}")

        return EXIT_ERROR


if __name__ == "__main__":
    raise SystemExit(main())
