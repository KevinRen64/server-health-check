from __future__ import annotations
from typing import Any, Dict, List
import json

from .checks import CheckResult

def results_to_dict(results: List[CheckResult]) -> Dict[str, Any]:
  return {
    "checks": [
      {
        "name": r.name,
        "value_percent": round(r.value, 2),
        "threshold_percent": r.threshold,
        "status": r.status,
        "details": r.details,
      }
      for r in results
    ]
  }
  
def format_text(results: List[CheckResult]) -> str:
  lines = []
  # Example: CPU   12.30% (threshold 80)  OK
  for r in results:
    lines.append(f"{r.name.upper():6} {r.value:>6.2f}% (threshold {r.threshold:.0f}%) {r.status}")
  return "\n".join (lines)
  
def format_json(payload: Dict[str, Any]) -> str:
  return json.dumps(payload, indent=2, ensure_ascii=False)