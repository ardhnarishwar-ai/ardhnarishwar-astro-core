"""
plugins/kp_system.py
Krishnamurti Paddhati (KP) Star Lord, Sub Lord (249 divisions), and Sub-Sub Lord calculator.
Consumes sidereal longitudes directly from `packet["D1"]`.
"""
from __future__ import annotations

from typing import Any, Dict, List, Tuple

VIMSHOTTARI_ORDER: List[Tuple[str, int]] = [
    ("Ketu", 7), ("Venus", 20), ("Sun", 6), ("Moon", 10),
    ("Mars", 7), ("Rahu", 18), ("Jupiter", 16), ("Saturn", 19), ("Mercury", 17),
]
TOTAL_DASHA_YEARS = 120.0
NAKSHATRA_SPAN = 360.0 / 27.0  # 13°20'

NAKSHATRA_NAMES: List[str] = [
    "Ashwini", "Bharani", "Krittika", "Rohini", "Mrigashira", "Ardra",
    "Punarvasu", "Pushya", "Ashlesha", "Magha", "Purva Phalguni", "Uttara Phalguni",
    "Hasta", "Chitra", "Swati", "Vishakha", "Anuradha", "Jyeshtha",
    "Mula", "Purva Ashadha", "Uttara Ashadha", "Shravana", "Dhanishta", "Shatabhisha",
    "Purva Bhadrapada", "Uttara Bhadrapada", "Revati",
]

SIGN_LORDS: Dict[int, str] = {
    1: "Mars", 2: "Venus", 3: "Mercury", 4: "Moon",
    5: "Sun", 6: "Mercury", 7: "Venus", 8: "Mars",
    9: "Jupiter", 10: "Saturn", 11: "Saturn", 12: "Jupiter",
}


def _rotated_cycle(start_lord: str) -> List[Tuple[str, int]]:
    idx = next(i for i, (lord, _) in enumerate(VIMSHOTTARI_ORDER) if lord == start_lord)
    return VIMSHOTTARI_ORDER[idx:] + VIMSHOTTARI_ORDER[:idx]


def compute_kp_lords(longitude: float) -> Dict[str, Any]:
    lon = float(longitude) % 360.0
    sign_num = int(lon // 30.0) + 1
    sign_lord = SIGN_LORDS.get(sign_num, "")
    nak_idx = int(lon // NAKSHATRA_SPAN)
    nak_name = NAKSHATRA_NAMES[nak_idx % 27]
    star_lord, _ = VIMSHOTTARI_ORDER[nak_idx % 9]
    offset_in_nak = lon - (nak_idx * NAKSHATRA_SPAN)

    sub_lord = ""
    sub_sub_lord = ""
    cursor = 0.0
    for s_lord, s_years in _rotated_cycle(star_lord):
        sub_span = NAKSHATRA_SPAN * (s_years / TOTAL_DASHA_YEARS)
        if offset_in_nak <= cursor + sub_span + 1e-12:
            sub_lord = s_lord
            offset_in_sub = max(0.0, offset_in_nak - cursor)
            sub_cursor = 0.0
            for ss_lord, ss_years in _rotated_cycle(sub_lord):
                ss_span = sub_span * (ss_years / TOTAL_DASHA_YEARS)
                if offset_in_sub <= sub_cursor + ss_span + 1e-12:
                    sub_sub_lord = ss_lord
                    break
                sub_cursor += ss_span
            break
        cursor += sub_span

    return {
        "longitude": round(lon, 6),
        "nakshatra": nak_name,
        "sign_lord": sign_lord,
        "star_lord": star_lord,
        "sub_lord": sub_lord,
        "sub_sub_lord": sub_sub_lord,
    }


def run(packet: Dict[str, Any]) -> Dict[str, Any]:
    d1 = packet.get("D1") or {}
    bodies_kp: Dict[str, Any] = {}
    for body, info in d1.items():
        if isinstance(info, dict) and "longitude" in info:
            bodies_kp[body] = compute_kp_lords(float(info["longitude"]))
    lagna_kp = bodies_kp.get("Lagna", {})
    return {
        "status": "ok",
        "lagna_sub_lord": lagna_kp.get("sub_lord", ""),
        "lagna_star_lord": lagna_kp.get("star_lord", ""),
        "bodies": bodies_kp,
    }
