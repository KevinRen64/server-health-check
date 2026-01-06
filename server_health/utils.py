from __future__ import annotations
from dataclasses import dataclass
from datetime import datetime, timezone

@dataclass(frozen=True)
class Thresholds:
  cpu: float
  mem: float
  disk: float

def utc_now_iso() -> str:
  return datetime.now(timezone.utc).isoformat()

def clamp_percent(value: float) -> float:
  # Avoid weird negative or >100 values
  if value < 0:
    return 0.0
  if value > 100:
    return 100.0
  return float(value)