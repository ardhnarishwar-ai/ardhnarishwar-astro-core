"""
core/jaimini_extended.py
Extended Jaimini Diagnostics for Ardhnarishwar-Astromedical-OS (v1.4.0):
- 12 House Arudha Padas (A1..A12) with classical 1st/7th exception rules,
  highlighting A6 (Roga Pada) and A8 (Mrityu Pada)
- Solar Aprakasha Upagrahas (Dhuma, Vyatipata, Parivesha, Indrachapa, Upaketu)
- Jaimini Narayana Dasha (12-sign sequence, variable years 1..12, and active period)
Consumes `chart_packet` directly (zero duplicate ephemeris calls).
"""

from __future__ import annotations

from datetime import datetime, timedelta, timezone
from typing import Any, Dict, List, Optional, Tuple
from zoneinfo import ZoneInfo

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

DUAL_LORDS: Dict[int, Tuple[str, str]] = {
    8: ("Mars", "Ketu"),
    11: ("Saturn", "Rahu"),
}

DIRECT_SIGNS = {1, 2, 3, 7, 8, 9}

EXALTATION_SIGN: Dict[str, int] = {
    "Sun": 1, "Moon": 2, "Mars": 10, "Mercury": 6,
    "Jupiter": 4, "Venus": 12, "Saturn": 7, "Rahu": 2, "Ketu": 8,
}
DEBILITATION_SIGN: Dict[str, int] = {
    "Sun": 7, "Moon": 8, "Mars": 4, "Mercury": 12,
    "Jupiter": 10, "Venus": 6, "Saturn": 1, "Rahu": 8, "Ketu": 2,
}


def _house_dist(from_sign: int, to_sign: int) -> int:
    return ((to_sign - from_sign) % 12) + 1


def _advance_signs(start_sign: int, steps: int, direction: int = 1) -> int:
    return ((start_sign - 1 + (steps * direction)) % 12) + 1


def _stronger_sign_jaimini(sign_a: int, sign_b: int, d1: Dict[str, Any], houses: Dict[str, Any]) -> int:
    occ_a = 0
    occ_b = 0
    for h_data in houses.values():
        if isinstance(h_data, dict):
            s_num = int(h_data.get("sign_num") or 0)
            if s_num == sign_a:
                occ_a = len(h_data.get("occupants") or [])
            elif s_num == sign_b:
                occ_b = len(h_data.get("occupants") or [])

    if occ_a != occ_b:
        return sign_a if occ_a > occ_b else sign_b

    lord_a = SIGN_LORDS[sign_a]
    lord_b = SIGN_LORDS[sign_b]
    dig_a = str((d1.get(lord_a) or {}).get("dignity", "")).lower()
    dig_b = str((d1.get(lord_b) or {}).get("dignity", "")).lower()
    if "exalt" in dig_a and "exalt" not in dig_b:
        return sign_a
    if "exalt" in dig_b and "exalt" not in dig_a:
        return sign_b

    return sign_a


def _effective_lord_sign(sign_num: int, d1: Dict[str, Any]) -> Tuple[str, int]:
    if sign_num in DUAL_LORDS:
        l1, l2 = DUAL_LORDS[sign_num]
        s1 = int((d1.get(l1) or {}).get("sign_num") or 0)
        s2 = int((d1.get(l2) or {}).get("sign_num") or 0)
        if s1 == sign_num and s2 and s2 != sign_num:
            return l2, s2
        if s2 == sign_num and s1 and s1 != sign_num:
            return l1, s1
        return (l1, s1) if s1 else (l2, s2)
    lord = SIGN_LORDS[sign_num]
    return lord, int((d1.get(lord) or {}).get("sign_num") or 0)


def compute_arudha_padas(d1: Dict[str, Any], lagna_sign: int) -> Dict[str, Any]:
    padas: Dict[str, Any] = {}
    for h_num in range(1, 13):
        house_sign = _advance_signs(lagna_sign, h_num - 1, 1)
        lord, lord_sign = _effective_lord_sign(house_sign, d1)
        if not lord_sign:
            continue

        dist = _house_dist(house_sign, lord_sign)
        raw_pada_sign = _advance_signs(lord_sign, dist - 1, 1)

        rel_from_house = _house_dist(house_sign, raw_pada_sign)
        exception_applied = False
        if rel_from_house in {1, 7}:
            pada_sign = _advance_signs(raw_pada_sign, 9, 1)
            exception_applied = True
        else:
            pada_sign = raw_pada_sign

        pada_house = _house_dist(lagna_sign, pada_sign)
        key = "AL" if h_num == 1 else ("UL" if h_num == 12 else f"A{h_num}")
        entry = {
            "house": h_num,
            "code": key,
            "lord": lord,
            "sign_num": pada_sign,
            "sign": SIGN_NAMES[pada_sign],
            "placed_in_d1_house": pada_house,
            "exception_applied": exception_applied,
        }
        padas[f"A{h_num}"] = entry

    return {
        "padas": padas,
        "arudha_lagna": padas.get("A1", {}),
        "roga_pada_a6": padas.get("A6", {}),
        "mrityu_pada_a8": padas.get("A8", {}),
        "upapada_a12": padas.get("A12", {}),
    }


def compute_solar_upagrahas(sun_lon: float, lagna_sign: int) -> Dict[str, Any]:
    s_lon = float(sun_lon) % 360.0
    dhuma = (s_lon + 133.33333333333334) % 360.0
    vyatipata = (360.0 - dhuma) % 360.0
    parivesha = (vyatipata + 180.0) % 360.0
    indrachapa = (360.0 - parivesha) % 360.0
    upaketu = (indrachapa + 16.666666666666668) % 360.0

    raw_map = {
        "Dhuma": dhuma,
        "Vyatipata": vyatipata,
        "Parivesha": parivesha,
        "Indrachapa": indrachapa,
        "Upaketu": upaketu,
    }

    out: Dict[str, Any] = {}
    for name, lon in raw_map.items():
        s_num = int(lon // 30.0) + 1
        out[name] = {
            "longitude": round(lon, 4),
            "degree_in_sign": round(lon % 30.0, 2),
            "sign_num": s_num,
            "sign": SIGN_NAMES[s_num],
            "d1_house": _house_dist(lagna_sign, s_num),
        }
    return out


def _narayana_sign_years(sign_num: int, d1: Dict[str, Any]) -> int:
    lord, lord_sign = _effective_lord_sign(sign_num, d1)
    if not lord_sign or lord_sign == sign_num:
        return 12

    direction = 1 if sign_num in DIRECT_SIGNS else -1
    if direction == 1:
        count = ((lord_sign - sign_num) % 12)
    else:
        count = ((sign_num - lord_sign) % 12)

    years = 12 if count == 0 else count

    if lord_sign == EXALTATION_SIGN.get(lord):
        years = min(12, years + 1)
    elif lord_sign == DEBILITATION_SIGN.get(lord):
        years = max(1, years - 1)

    return max(1, min(12, years))


def compute_narayana_dasha(
    d1: Dict[str, Any],
    houses: Dict[str, Any],
    birth_meta: Dict[str, Any],
    *,
    year_days: float = 365.2425,
    reference_dt: Optional[datetime] = None,
) -> Dict[str, Any]:
    lagna_sign = int((d1.get("Lagna") or {}).get("sign_num") or 0)
    dt_str = str(birth_meta.get("datetime") or "").strip()
    tz_str = str(birth_meta.get("timezone") or "UTC").strip()

    if not lagna_sign or not dt_str:
        return {"status": "skipped", "reason": "missing Lagna or birth datetime"}

    birth_dt = datetime.fromisoformat(dt_str)
    if birth_dt.tzinfo is None:
        birth_dt = birth_dt.replace(tzinfo=ZoneInfo(tz_str) if tz_str else timezone.utc)

    ref = reference_dt or datetime.now(birth_dt.tzinfo or timezone.utc)
    if ref.tzinfo is None:
        ref = ref.replace(tzinfo=birth_dt.tzinfo or timezone.utc)

    seventh_sign = _advance_signs(lagna_sign, 6, 1)
    start_sign = _stronger_sign_jaimini(lagna_sign, seventh_sign, d1, houses)
    direction = 1 if start_sign in DIRECT_SIGNS else -1

    modality = start_sign % 3
    step_jump = 1 if modality == 1 else (6 if modality == 2 else 5)

    visited: List[int] = []
    curr = start_sign
    for _ in range(12):
        while curr in visited:
            curr = _advance_signs(curr, 1, direction)
        visited.append(curr)
        curr = _advance_signs(curr, step_jump, direction)

    periods: List[Dict[str, Any]] = []
    active_period: Optional[Dict[str, Any]] = None
    cursor = birth_dt

    for s_num in visited:
        yrs = _narayana_sign_years(s_num, d1)
        p_start = cursor
        p_end = p_start + timedelta(days=yrs * year_days)
        entry = {
            "sign_num": s_num,
            "sign": SIGN_NAMES[s_num],
            "lord": SIGN_LORDS[s_num],
            "years": yrs,
            "start": p_start.date().isoformat(),
            "end": p_end.date().isoformat(),
        }
        periods.append(entry)
        if p_start <= ref < p_end:
            active_period = entry
        cursor = p_end

    return {
        "status": "ok",
        "system": "Narayana",
        "start_sign": SIGN_NAMES[start_sign],
        "direction": "Direct" if direction == 1 else "Reverse",
        "active": active_period or {},
        "periods": periods,
    }


def evaluate_jaimini_extended(packet: Dict[str, Any]) -> Dict[str, Any]:
    d1 = packet.get("D1") or {}
    houses = packet.get("houses") or {}
    birth_meta = packet.get("birth_meta") or {}
    lagna_sign = int((d1.get("Lagna") or {}).get("sign_num") or 0)
    sun_lon = (d1.get("Sun") or {}).get("longitude")
    if not lagna_sign:
        return {"status": "skipped", "reason": "missing Lagna sign_num"}
    arudhas = compute_arudha_padas(d1, lagna_sign)
    upagrahas = compute_solar_upagrahas(float(sun_lon), lagna_sign) if sun_lon is not None else {}
    narayana = compute_narayana_dasha(d1, houses, birth_meta)
    return {
        "status": "ok",
        "arudha_padas": arudhas,
        "solar_upagrahas": upagrahas,
        "narayana_dasha": narayana,
    }


def run(packet: Dict[str, Any]) -> Dict[str, Any]:
    return evaluate_jaimini_extended(packet)
