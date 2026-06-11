"""Persistence helpers — load and save counter state to JSON."""

from __future__ import annotations

import json
import uuid
from pathlib import Path
from typing import Any

_SAVE_FILE = Path(__file__).parent.parent / "counters.json"

# Default counters shown on very first launch
_DEFAULT_COUNTERS: list[dict[str, Any]] = [
    {
        "id": str(uuid.uuid4()),
        "name": "Eggs in fridge",
        "value": 0.0,
        "step": 1.0,
        "color": "#4ade80",
        "start_value": 0.0,
    },
    {
        "id": str(uuid.uuid4()),
        "name": "CVs sent",
        "value": 0.0,
        "step": 1.0,
        "color": "#60a5fa",
        "start_value": 0.0,
    },
]


def load_counters() -> list[dict[str, Any]]:
    """Load counters from the JSON save file.

    Returns default counters on first run (file missing).
    """
    if not _SAVE_FILE.exists():
        return [dict(c) for c in _DEFAULT_COUNTERS]

    try:
        data = json.loads(_SAVE_FILE.read_text(encoding="utf-8"))
        if isinstance(data, list):
            # Back-fill any missing keys from older saves
            for counter in data:
                counter.setdefault("id", str(uuid.uuid4()))
                counter.setdefault("step", 1.0)
                counter.setdefault("color", "#60a5fa")
                counter.setdefault("start_value", 0.0)
                # Ensure numeric types
                counter["value"] = float(counter.get("value", 0.0))
                counter["step"] = float(counter["step"])
                counter["start_value"] = float(counter["start_value"])
            return data
    except (json.JSONDecodeError, OSError):
        pass

    return [dict(c) for c in _DEFAULT_COUNTERS]


def save_counters(counters: list[dict[str, Any]]) -> None:
    """Persist counters to the JSON save file."""
    try:
        _SAVE_FILE.write_text(
            json.dumps(counters, indent=2, ensure_ascii=False),
            encoding="utf-8",
        )
    except OSError as exc:
        print(f"[Counter App] Warning: could not save counters — {exc}")


def new_counter(name: str = "New Counter") -> dict[str, Any]:
    """Return a fresh counter dict with a unique id."""
    return {
        "id": str(uuid.uuid4()),
        "name": name,
        "value": 0.0,
        "step": 1.0,
        "color": "#a78bfa",
        "start_value": 0.0,
    }
