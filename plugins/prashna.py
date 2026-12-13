"""
plugins/prashna.py
Prashna (Horary) Chart & Tajika Verdict Engine for Ardhnarishwar-Astromedical-OS.
Uses `core.vedic_toolkit.analysis.chart` (single ephemeris) and `plugins.kp_system`.
"""
from __future__ import annotations

from datetime import datetime, timezone
from typing import Any, Dict, Optional

from core.vedic_toolkit import analysis
from plugins import kp_system

SIGN_LORDS: Dict[int, str] = {
    1: "Mars", 2: "Venus", 3: "Mercury", 4: "Moon",
    5: "Sun", 6: "Mercury", 7: "Venus", 8: "Mars",
    9: "Jupiter", 10: "Saturn", 11: "Saturn", 12: "Jupiter",
}

SIGN_TO_NUM: Dict[str, int] = {
    "aries": 1, "ar": 1, "taurus": 2, "ta": 2, "gemini": 3, "ge": 3,
    "cancer": 4, "cn": 4, "leo": 5, "le": 5, "virgo": 6, "vi": 6,
    "libra": 7, "li": 7, "scorpio": 8, "sc": 8, "sagittarius": 9, "sg": 9,
    "capricorn": 10, "cp": 10, "aquarius": 11, "aq": 11, "pisces": 12, "pi": 12,
}

MEAN_SPEED: Dict[str, float] = {
    "Moon": 13.18, "Mercury": 1.38, "Venus": 1.20, "Sun": 0.985,
    "Mars": 0.524, "Jupiter": 0.083, "Saturn": 0.033,
}

DEEPTAMSHA: Dict[str, float] = {
    "Sun": 15.0, "Moon": 12.0, "Mars": 8.0, "Mercury": 7.0,
    "Jupiter": 9.0, "Venus": 7.0, "Saturn": 9.0,
}

TAJIKA_FRIENDLY_HOUSES = {1, 3, 5, 9, 11}
TAJIKA_CHALLENGING_HOUSES = {4, 7, 10}


def _norm_sign(val: Any) -> int:
    if isinstance(val, int) and 1 <= val <= 12:
        return val
    return SIGN_TO_NUM.get(str(val or "").strip().lower(), 0)


def _evaluate_tajika_yoga(
    lord_a: str, pos_a: Dict[str, Any], lord_b: str, pos_b: Dict[str, Any]
) -> Dict[str, Any]:
    if lord_a == lord_b:
        return {
            "yoga": "Self-Signification (Same Lord)",
            "nature": "Favorable",
            "orb_diff": 0.0,
            "detail": f"{lord_a} rules both Lagna and the query house.",
        }
    if lord_a not in MEAN_SPEED or lord_b not in MEAN_SPEED:
        return {
            "yoga": "Node Involvement",
            "nature": "Mixed",
            "orb_diff": 0.0,
            "detail": "Rahu/Ketu involvement requires Sub Lord confirmation.",
        }

    sign_a = _norm_sign(pos_a.get("sign"))
    sign_b = _norm_sign(pos_b.get("sign"))
    deg_a = float(pos_a.get("degree_in_sign") or (float(pos_a.get("longitude", 0.0)) % 30.0))
    deg_b = float(pos_b.get("degree_in_sign") or (float(pos_b.get("longitude", 0.0)) % 30.0))

    house_diff = ((sign_b - sign_a) % 12) + 1
    if house_diff not in (TAJIKA_FRIENDLY_HOUSES | TAJIKA_CHALLENGING_HOUSES):
        return {
            "yoga": "No Tajika Aspect",
            "nature": "Neutral / Delayed",
            "orb_diff": round(abs(deg_a - deg_b), 2),
            "detail": f"{lord_a} and {lord_b} are in {house_diff}/12 relationship.",
        }

    if MEAN_SPEED[lord_a] >= MEAN_SPEED[lord_b]:
        fast_lord, fast_deg, fast_retro = lord_a, deg_a, bool(pos_a.get("retrograde"))
        slow_lord, slow_deg = lord_b, deg_b
    else:
        fast_lord, fast_deg, fast_retro = lord_b, deg_b, bool(pos_b.get("retrograde"))
        slow_lord, slow_deg = lord_a, deg_a

    max_orb = (DEEPTAMSHA[fast_lord] + DEEPTAMSHA[slow_lord]) / 2.0
    degree_gap = slow_deg - fast_deg

    if abs(degree_gap) > max_orb:
        return {
            "yoga": "Out of Orb",
            "nature": "Weak / Unformed",
            "orb_diff": round(abs(degree_gap), 2),
            "detail": f"Degree gap {abs(degree_gap):.2f}° exceeds Tajika orb {max_orb:.1f}°.",
        }

    aspect_tone = "Harmonious" if house_diff in TAJIKA_FRIENDLY_HOUSES else "Effort / Friction"
    if degree_gap > 0 and not fast_retro:
        return {
            "yoga": f"Ithasala ({aspect_tone})",
            "nature": "Favorable" if house_diff in TAJIKA_FRIENDLY_HOUSES else "Favorable with Effort",
            "orb_diff": round(degree_gap, 2),
            "detail": f"Faster {fast_lord} ({fast_deg:.2f}°) is applying to {slow_lord} ({slow_deg:.2f}°).",
        }
    return {
        "yoga": f"Easrapha ({aspect_tone})",
        "nature": "Unfavorable / Past",
        "orb_diff": round(abs(degree_gap), 2),
        "detail": f"Faster {fast_lord} ({fast_deg:.2f}°) has separated from {slow_lord} ({slow_deg:.2f}°).",
    }


def evaluate_prashna(
    *,
    query_house: int,
    query_text: str = "",
    query_dt: Optional[str] = None,
    timezone_str: str = "Asia/Kolkata",
    latitude: float = 28.6139,
    longitude: float = 77.2090,
) -> Dict[str, Any]:
    q_house = max(1, min(12, int(query_house)))
    dt_iso = query_dt or datetime.now(timezone.utc).astimezone().strftime("%Y-%m-%dT%H:%M:%S")

    raw_q = analysis.chart({
        "datetime": dt_iso,
        "timezone": timezone_str,
        "latitude": float(latitude),
        "longitude": float(longitude),
    })

    positions = raw_q.get("positions") or {}
    lagna_pos = positions.get("Lagna") or positions.get("Asc") or {}
    lagna_sign = _norm_sign(lagna_pos.get("sign"))
    if not lagna_sign and "sign_index" in lagna_pos:
        lagna_sign = int(lagna_pos["sign_index"]) + 1
    if not lagna_sign:
        return {"status": "error", "reason": "Unable to resolve Prashna Lagna"}

    target_sign = ((lagna_sign - 1 + (q_house - 1)) % 12) + 1
    lagna_lord = SIGN_LORDS[lagna_sign]
    quesited_lord = SIGN_LORDS[target_sign]

    tajika = _evaluate_tajika_yoga(
        lagna_lord, positions.get(lagna_lord) or {},
        quesited_lord, positions.get(quesited_lord) or {},
    )

    cusps = kp_system.compute_placidus_cusps({
        "datetime": dt_iso, "timezone": timezone_str,
        "latitude": latitude, "longitude": longitude,
    })
    q_cusp_sub = (cusps.get(str(q_house)) or {}).get("sub_lord", "")

    moon_pos = positions.get("Moon") or {}
    moon_sign = _norm_sign(moon_pos.get("sign"))
    moon_house = ((moon_sign - lagna_sign) % 12) + 1 if moon_sign else 0

    return {
        "status": "ok",
        "query_text": query_text,
        "query_house": q_house,
        "query_datetime": dt_iso,
        "prashna_lagna_sign": lagna_pos.get("sign", ""),
        "lagna_lord": lagna_lord,
        "quesited_sign_num": target_sign,
        "quesited_lord": quesited_lord,
        "kp_query_cusp_sub_lord": q_cusp_sub,
        "moon_house": moon_house,
        "tajika_analysis": tajika,
        "verdict": tajika["nature"],
    }


def run(packet: Dict[str, Any]) -> Dict[str, Any]:
    extra = packet.get("extra") or {}
    q_cfg = extra.get("prashna_query")
    if not isinstance(q_cfg, dict) or "query_house" not in q_cfg:
        return {
            "status": "standby",
            "note": "Pass extra.prashna_query={'query_house': 6, 'query_text': '...'} or call evaluate_prashna().",
        }
    meta = packet.get("birth_meta") or {}
    return evaluate_prashna(
        query_house=int(q_cfg["query_house"]),
        query_text=str(q_cfg.get("query_text", "")),
        query_dt=q_cfg.get("query_dt"),
        timezone_str=str(q_cfg.get("timezone") or meta.get("timezone") or "Asia/Kolkata"),
        latitude=float(q_cfg.get("latitude") if q_cfg.get("latitude") is not None else meta.get("latitude", 28.6139)),
        longitude=float(q_cfg.get("longitude") if q_cfg.get("longitude") is not None else meta.get("longitude", 77.2090)),
    )
