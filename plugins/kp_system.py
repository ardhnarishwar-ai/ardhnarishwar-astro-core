"""
plugins/kp_system.py
Krishnamurti Paddhati (KP) Star Lord, Sub Lord (249 divisions), Sub-Sub Lord,
and KP 12 Placidus House Cusps calculator.
Consumes sidereal longitudes from `packet["D1"]` and birth coordinates from `packet["birth_meta"]`.
"""
from __future__ import annotations

from datetime import datetime, timezone
from typing import Any, Dict, List, Tuple
from zoneinfo import ZoneInfo

import swisseph as swe

VIMSHOTTARI_ORDER: List[Tuple[str, int]] = [
    ("Ketu", 7), ("Venus", 20), ("Sun", 6), ("Moon", 10),
    ("Mars", 7), ("Rahu", 18), ("Jupiter", 16), ("Saturn", 19), ("Mercury", 17),
]
TOTAL_DASHA_YEARS = 120.0
NAKSHATRA_SPAN = 360.0 / 27.0

NAKSHATRA_NAMES: List[str] = [
    "Ashwini", "Bharani", "Krittika", "Rohini", "Mrigashira", "Ardra",
    "Punarvasu", "Pushya", "Ashlesha", "Magha", "Purva Phalguni", "Uttara Phalguni",
    "Hasta", "Chitra", "Swati", "Vishakha", "Anuradha", "Jyeshtha",
    "Mula", "Purva Ashadha", "Uttara Ashadha", "Shravana", "Dhanishta", "Shatabhisha",
    "Purva Bhadrapada", "Uttara Bhadrapada", "Revati",
]

SIGN_NAMES: Dict[int, str] = {
    1: "Aries", 2: "Taurus", 3: "Gemini", 4: "Cancer",
    5: "Leo", 6: "Virgo", 7: "Libra", 8: "Scorpio",
    9: "Sagittarius", 10: "Capricorn", 11: "Aquarius", 12: "Pisces",
}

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
    deg_in_sign = lon - ((sign_num - 1) * 30.0)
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
        "sign_num": sign_num,
        "sign": SIGN_NAMES.get(sign_num, ""),
        "degree_in_sign": round(deg_in_sign, 6),
        "nakshatra": nak_name,
        "sign_lord": sign_lord,
        "star_lord": star_lord,
        "sub_lord": sub_lord,
        "sub_sub_lord": sub_sub_lord,
    }


def _to_jd_ut(dt_str: str, tz_str: str) -> float:
    dt = datetime.fromisoformat(dt_str)
    if dt.tzinfo is None:
        tz = ZoneInfo(tz_str) if tz_str else timezone.utc
        dt = dt.replace(tzinfo=tz)
    dt_utc = dt.astimezone(timezone.utc)
    hour_decimal = (
        dt_utc.hour
        + (dt_utc.minute / 60.0)
        + (dt_utc.second / 3600.0)
        + (dt_utc.microsecond / 3_600_000_000.0)
    )
    return float(swe.julday(dt_utc.year, dt_utc.month, dt_utc.day, hour_decimal, swe.GREG_CAL))


def compute_placidus_cusps(birth_meta: Dict[str, Any]) -> Dict[str, Any]:
    dt_str = str(birth_meta.get("datetime") or "").strip()
    tz_str = str(birth_meta.get("timezone") or "UTC").strip()
    lat = birth_meta.get("latitude")
    lon = birth_meta.get("longitude")
    if not dt_str or lat is None or lon is None:
        return {}

    jd_ut = _to_jd_ut(dt_str, tz_str)
    swe.set_sid_mode(swe.SIDM_KRISHNAMURTI, 0, 0)
    cusps_raw, _ = swe.houses_ex(jd_ut, float(lat), float(lon), b"P", swe.FLG_SIDEREAL)

    if len(cusps_raw) == 13:
        cusp_lons = [float(cusps_raw[i]) for i in range(1, 13)]
    else:
        cusp_lons = [float(cusps_raw[i]) for i in range(12)]

    cusps_map: Dict[str, Any] = {}
    for idx, c_lon in enumerate(cusp_lons, start=1):
        entry = compute_kp_lords(c_lon)
        entry["cusp"] = idx
        cusps_map[str(idx)] = entry
    return cusps_map


def run(packet: Dict[str, Any]) -> Dict[str, Any]:
    d1 = packet.get("D1") or {}
    birth_meta = packet.get("birth_meta") or {}

    bodies_kp: Dict[str, Any] = {}
    for body, info in d1.items():
        if isinstance(info, dict) and "longitude" in info:
            bodies_kp[body] = compute_kp_lords(float(info["longitude"]))

    cusps_kp: Dict[str, Any] = {}
    cusp_error = ""
    try:
        cusps_kp = compute_placidus_cusps(birth_meta)
    except Exception as exc:
        cusp_error = str(exc)

    medical_cusps: Dict[str, Any] = {}
    for c_num in ("1", "6", "8", "12"):
        c_data = cusps_kp.get(c_num) or {}
        if c_data:
            medical_cusps[f"Cusp_{c_num}"] = {
                "sign": c_data.get("sign", ""),
                "sign_lord": c_data.get("sign_lord", ""),
                "star_lord": c_data.get("star_lord", ""),
                "sub_lord": c_data.get("sub_lord", ""),
                "sub_sub_lord": c_data.get("sub_sub_lord", ""),
            }

    lagna_kp = bodies_kp.get("Lagna", {})
    result: Dict[str, Any] = {
        "status": "ok",
        "lagna_sub_lord": lagna_kp.get("sub_lord", ""),
        "lagna_star_lord": lagna_kp.get("star_lord", ""),
        "bodies": bodies_kp,
        "cusps": cusps_kp,
        "medical_cusps": medical_cusps,
    }
    if cusp_error:
        result["cusp_warning"] = cusp_error
    return result
