#!/usr/bin/env python3
"""
plugins/yogas.py
Evaluates 170 classical Parashari/Jaimini Natal Yogas & Raaja Yoga pairs
from vendors/vedic-astrology-toolkit using unified chart_packet longitudes.
"""

from __future__ import annotations

import sys
from pathlib import Path
from typing import Any, Dict, List

VENDOR_PATH = Path(__file__).resolve().parent.parent / "vendors" / "vedic-astrology-toolkit"
if str(VENDOR_PATH) not in sys.path:
    sys.path.insert(0, str(VENDOR_PATH))

from vedic_toolkit import yogas as _vt_yogas  # noqa: E402


def _extract_lon(info: Any) -> float | None:
    if isinstance(info, (int, float)):
        return float(info)
    if isinstance(info, dict):
        for k in ("longitude", "lon", "deg", "degree"):
            if info.get(k) is not None:
                return float(info[k])
    return None


def run(packet: Dict[str, Any]) -> Dict[str, Any]:
    positions = packet.get("positions") or packet.get("planets") or {}
    longitudes: Dict[str, float] = {}
    speeds: Dict[str, float] = {}

    for body, info in positions.items():
        val = _extract_lon(info)
        if val is not None:
            longitudes[body] = val
            if isinstance(info, dict) and info.get("speed") is not None:
                speeds[body] = float(info["speed"])

    if "Asc" not in longitudes:
        for alias in ("Lagna", "Ascendant", "asc", "lagna"):
            if alias in longitudes:
                longitudes["Asc"] = longitudes[alias]
                break
        if "Asc" not in longitudes:
            lagna_val = _extract_lon(packet.get("lagna"))
            if lagna_val is not None:
                longitudes["Asc"] = lagna_val

    raw = _vt_yogas.evaluate(longitudes, varga=1, speeds=speeds or None)

    active_yogas: List[Dict[str, Any]] = []
    for rule in raw.get("rules") or []:
        if rule.get("status") == "conditions_met":
            cond = rule.get("conditions") or {}
            active_yogas.append(
                {
                    "name": rule.get("name", ""),
                    "category": rule.get("category", ""),
                    "pdf_page": rule.get("pdf_page"),
                    "participants": cond.get("participants") or [],
                }
            )

    nature = raw.get("nature") or {}
    return {
        "status": "ok",
        "rules_checked": int(raw.get("rules_checked", 170)),
        "active_count": len(active_yogas),
        "active_yogas": active_yogas,
        "raaja_pairs": raw.get("raaja_pairs") or [],
        "benefics": nature.get("benefics") or [],
        "malefics": nature.get("malefics") or [],
    }
