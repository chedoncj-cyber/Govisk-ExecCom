"""
correctness_monitor.py — rolling record of measured correctness scores so the
number is tracked over time ("the dashboard number"), not computed once.

Scores are appended to a JSONL log (plain append — safe on any filesystem incl.
the Azure Files mount, no locking needed). Each datapoint is produced PASSIVELY
when a document/report is generated anyway, so there is NO extra LLM cost.

    record({"doc_type": "fdd", "erp_system": "...", "overall": 87.5, "subscores": {...}})
    summary(days=30)  -> {"count", "mean_overall", "mean_subscores", "by_group", "trend"}
"""
from __future__ import annotations

import os
import json
import threading
from datetime import datetime, timezone, timedelta
from pathlib import Path

_LOCK = threading.Lock()


def _log_path() -> Path:
    for cand in (os.getenv("CORRECTNESS_LOG_DIR"), os.getenv("DATA_DIR"),
                 os.getenv("CORPUS_DB_DIR"), str(Path(__file__).parent.parent / ".tmp")):
        if not cand:
            continue
        try:
            p = Path(cand)
            p.mkdir(parents=True, exist_ok=True)
            return p / "correctness_scores.jsonl"
        except Exception:
            continue
    p = Path(__file__).parent.parent / ".tmp"
    p.mkdir(parents=True, exist_ok=True)
    return p / "correctness_scores.jsonl"


def record(score: dict) -> bool:
    """Append one correctness datapoint. Best-effort; never raises."""
    if not isinstance(score, dict):
        return False
    row = dict(score)
    row.setdefault("ts", datetime.now(timezone.utc).isoformat())
    try:
        with _LOCK:
            with open(_log_path(), "a", encoding="utf-8") as f:
                f.write(json.dumps(row, ensure_ascii=False) + "\n")
        return True
    except Exception:
        return False


def _read(days: int) -> list[dict]:
    path = _log_path()
    if not path.exists():
        return []
    cutoff = datetime.now(timezone.utc) - timedelta(days=days)
    rows = []
    try:
        with open(path, encoding="utf-8") as f:
            for line in f:
                line = line.strip()
                if not line:
                    continue
                try:
                    r = json.loads(line)
                except Exception:
                    continue
                try:
                    if datetime.fromisoformat(r.get("ts", "")) < cutoff:
                        continue
                except Exception:
                    pass
                rows.append(r)
    except Exception:
        return []
    return rows


def summary(days: int = 30, group_key: str = "") -> dict:
    """Rolling aggregate: mean overall + per-dimension, optional per-group
    breakdown, and a per-day trend."""
    rows = [r for r in _read(days) if isinstance(r.get("overall"), (int, float))]
    if not rows:
        return {"count": 0, "mean_overall": None, "days": days,
                "note": "no correctness datapoints yet — generate a report/doc to start the baseline"}
    n = len(rows)
    mean_overall = round(sum(r["overall"] for r in rows) / n, 1)

    dims: dict[str, list] = {}
    for r in rows:
        for k, v in (r.get("subscores") or {}).items():
            if isinstance(v, (int, float)):
                dims.setdefault(k, []).append(v)
    mean_subscores = {k: round(sum(v) / len(v), 3) for k, v in dims.items()}

    by_group = {}
    if group_key:
        buckets: dict[str, list] = {}
        for r in rows:
            buckets.setdefault(str(r.get(group_key, "?")), []).append(r["overall"])
        by_group = {k: round(sum(v) / len(v), 1) for k, v in buckets.items()}

    trend: dict[str, list] = {}
    for r in rows:
        day = (r.get("ts") or "")[:10]
        trend.setdefault(day, []).append(r["overall"])
    trend_daily = {d: round(sum(v) / len(v), 1) for d, v in sorted(trend.items())}

    return {
        "count": n, "days": days, "mean_overall": mean_overall,
        "mean_subscores": mean_subscores, "by_group": by_group,
        "trend_daily": trend_daily,
        "latest": rows[-1],
    }


if __name__ == "__main__":
    print("correctness log:", _log_path())
    print(json.dumps(summary(), indent=2))
