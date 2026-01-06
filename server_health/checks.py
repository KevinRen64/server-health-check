from __future__ import annotations
from dataclasses import dataclass
from typing import Optional, Dict, Any
import os
import psutil

from .utils import clamp_percent

@dataclass
class CheckResult:
  name: str
  value: float
  threshold: float
  status: str #"OK | WARN"
  details: Dict[str, Any]

def check_cpu(threshold: float, interval: float = 0.4) -> CheckResult:
  # interval helps get a meaningful CPU percent
  value = clamp_percent(psutil.cpu_percent(interval=interval))
  status = "WARN" if value >= threshold else "OK"
  details = {
    "cores_logical": psutil.cpu_count(logical=True),
    "cores_physical": psutil.cpu_count(logical=False),
  }
  return CheckResult("cpu", value, threshold, status, details)

def check_memory(threshold: float) -> CheckResult:
  vm = psutil.virtual_memory()
  value = clamp_percent(vm.percent)
  status = "WARN" if value >= threshold else "OK"
  details = {
    "total_bytes": int(vm.total),
    "available_bytes": int(vm.available),
    "used_bytes": int(vm.used),
  }
  return CheckResult("memory", value, threshold, status, details) 

def check_disk(threshold: float, path: str = "/") -> CheckResult:
  # Normalize path (esp. Windows or weird inputs)
  p = os.path.abspath(path)
  du = psutil.disk_usage(p)
  value = clamp_percent(du.percent)
  status = "WARN" if value >= threshold else "OK"
  details = {
    "path": p,
    "total_bytes": int(du.total),
    "used_bytes": int(du.used),
    "free_bytes": int(du.free),
  }
  return CheckResult("disk", value, threshold, status, details)

def run_checks(
    do_cpu: bool,
    do_mem: bool,
    do_disk: bool,
    thresholds: Dict[str, float],
    disk_path: str = "/",
    cpu_interval: float = 0.4
) -> list[CheckResult]:
  results: list[CheckResult] = []

  if do_cpu:
    results.append(check_cpu(thresholds["cpu"], interval=cpu_interval))
  
  if do_mem:
    results.append(check_memory(thresholds["mem"]))
  
  if do_disk:
    results.append(check_disk(thresholds["disk"], path=disk_path))
  
  return results