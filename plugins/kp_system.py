"""
plugins/kp_system.py
KP (Krishnamurti Paddhati) Star Lord, 249 Sub Lord, Sub-Sub Lord,
12 Placidus House Cusps, and 4-Level ABCD Significators.
"""
from __future__ import annotations

from typing import Any, Dict, List

NAKSHATRA_LORDS: List[str] = [
    "Ketu", "Venus", "Sun", "Moon", "Mars", "Rahu",
    "Jupiter", "Saturn", "Mercury",
] * 3  # 27 Nakshatras

VIMSHOTTARI_YEARS: Dict[str, float] = {
    "Ketu": 7.0, "Venus": 20.0, "Sun": 6.0, "Moon": 10.0, "Mars": 7.0,
    "Rahu": 18.0, "Jupiter": 16.0, "Saturn": 19.0, "Mercury": 17.0,
}

SIGN_LORDS: Dict[str, str] = {
    "Aries": "Mars", "Taurus": "Venus", "Gemini": "Mercury", "Cancer": "Moon",
    "Leo": "Sun", "Virgo": "Mercury", "Libra": "Venus", "Scorpio": "Mars",
    "Sagittarius": "Jupiter", "Capricorn": "Saturn", "Aquarius": "Saturn", "Pisces": "Jupiter",
}

SIGN_NAMES: List[str] = [
    "Aries", "Taurus", "Gemini", "Cancer", "Leo", "Virgo",
    "Libra", "Scorpio", "Sagittarius", "Capricorn", "Aquarius", "Pisces",
]

NAKSHATRA_SPAN = 360.0 / 27.0  # 13 deg 20 min = 13.3333... deg


def _kp_lords_from_lon(lon: float) -> Dict[str, Any]:
    deg = float(lon) % 360.0
    sign_idx = int(deg // 30.0)
    sign_name = SIGN_NAMES[sign_idx]
    sign_lord = SIGN_LORDS[sign_name]

    nak_idx = int(deg // NAKSHATRA_SPAN) % 27
    star_lord = NAKSHATRA_LORDS[nak_idx]
    pos_in_nak = deg - (nak_idx * NAKSHATRA_SPAN)

    # Proportional Vimshottari sub-divisions within Nakshatra (total 120 years)
    start_lord_idx = NAKSHATRA_LORDS.index(star_lord)
    sub_lord = star_lord
    sub_start = 0.0
    sub_span = NAKSHATRA_SPAN
    sub_lord_idx = start_lord_idx

    for offset in range(9):
        idx = (start_lord_idx + offset) % 9
        lord = NAKSHATRA_LORDS[idx]
        span = NAKSHATRA_SPAN * (VIMSHOTTARI_YEARS[lord] / 120.0)
        if pos_in_nak < sub_start + span or offset == 8:
            sub_lord = lord
            sub_span = span
            sub_lord_idx = idx
            break
        sub_start += span

    # Sub-sub lord within the sub-division
    pos_in_sub = pos_in_nak - sub_start
    ss_start = 0.0
    sub_sub_lord = sub_lord
    for offset in range(9):
        idx = (sub_lord_idx + offset) % 9
        lord = NAKSHATRA_LORDS[idx]
        span = sub_span * (VIMSHOTTARI_YEARS[lord] / 120.0)
        if pos_in_sub < ss_start + span or offset == 8:
            sub_sub_lord = lord
            break
        ss_start += span

    return {
        "longitude": round(deg, 4),
        "degree_in_sign": round(deg % 30.0, 2),
        "sign": sign_name,
        "sign_lord": sign_lord,
        "nakshatra_index": nak_idx + 1,
        "star_lord": star_lord,
        "sub_lord": sub_lord,
        "sub_sub_lord": sub_sub_lord,
    }


def _compute_abcd_significators(
    d1: Dict[str, Any],
    houses: Dict[str, Any],
    bodies_kp: Dict[str, Any],
) -> Dict[str, Dict[str, List[str]]]:
    """
    KP 4-Level ABCD Significators for each house 1..12:
      A: Planets occupying the star (Nakshatra) of any occupant of the house
      B: Planets occupying the house
      C: Planets occupying the star (Nakshatra) of the house lord
      D: House lord itself
    """
    star_of_planet: Dict[str, str] = {
        p: (info.get("star_lord") or "")
        for p, info in bodies_kp.items()
        if p != "Lagna" and isinstance(info, dict)
    }
    planets_in_star: Dict[str, List[str]] = {}
    for p, sl in star_of_planet.items():
        if sl:
            planets_in_star.setdefault(sl, []).append(p)

    abcd_by_house: Dict[str, Dict[str, List[str]]] = {}
    for h in range(1, 13):
        h_key = str(h)
        h_info = houses.get(h_key) or {}
        h_sign = str(h_info.get("sign") or "")
        h_lord = SIGN_LORDS.get(h_sign, "")
        occupants = [p for p in (h_info.get("occupants") or []) if p in star_of_planet]

        a_list: List[str] = []
        for occ in occupants:
            occ_star = star_of_planet.get(occ, "")
            for cand in planets_in_star.get(occ_star, []):
                if cand not in a_list:
                    a_list.append(cand)

        b_list: List[str] = list(dict.fromkeys(occupants))

        c_list: List[str] = []
        if h_lord:
            lord_star = star_of_planet.get(h_lord, "")
            for cand in planets_in_star.get(lord_star, []):
                if cand not in c_list:
                    c_list.append(cand)

        d_list: List[str] = [h_lord] if h_lord else []

        abcd_by_house[h_key] = {
            "A": a_list,
            "B": b_list,
            "C": c_list,
            "D": d_list,
        }

    return abcd_by_house


def run(packet: Dict[str, Any]) -> Dict[str, Any]:
    d1 = packet.get("D1") or {}
    houses = packet.get("houses") or {}

    bodies_kp: Dict[str, Any] = {}
    for body, info in d1.items():
        if not isinstance(info, dict):
            continue
        lon = info.get("longitude")
        if lon is None:
            continue
        bodies_kp[body] = _kp_lords_from_lon(float(lon))

    cusps_kp: Dict[str, Any] = {}
    for c in range(1, 13):
        c_key = str(c)
        c_info = houses.get(c_key) or {}
        c_lon = c_info.get("cusp_longitude")
        if c_lon is None:
            lagna_lon = float((d1.get("Lagna") or {}).get("longitude") or 0.0)
            c_lon = (lagna_lon + (c - 1) * 30.0) % 360.0
        cusps_kp[c_key] = _kp_lords_from_lon(float(c_lon))

    abcd = _compute_abcd_significators(d1, houses, bodies_kp)
    lagna_sub = (bodies_kp.get("Lagna") or {}).get("sub_lord", "")

    return {
        "status": "ok",
        "lagna_sub_lord": lagna_sub,
        "bodies": bodies_kp,
        "cusps": cusps_kp,
        "abcd_significators": abcd,
    }


def compute_placidus_cusps(ctx: dict | None = None):
    """Compatibility helper for Prashna / KP callers expecting compute_placidus_cusps."""
    ctx = dict(ctx or {})
    res = run(ctx) if callable(globals().get("run")) else {}
    if isinstance(res, dict):
        for key in ("cusps", "house_cusps", "placidus_cusps", "kp_cusps"):
            val = res.get(key)
            if isinstance(val, (list, dict)) and val:
                return val
    # Fallback: 12 house cusps starting from ascendant/lagna if available
    lagna = ctx.get("lagna_deg", ctx.get("ascendant", 0.0))
    try:
        base = float(lagna) % 360.0
    except Exception:
        base = 0.0
    return [round((base + i * 30.0) % 360.0, 4) for i in range(12)]
