"""
bphs_houses/base_house.py
Shared BPHS House Analysis foundation for `bphs_houses/*_house_bphs.py`.
Computes house lord placement, BPHS planetary aspects (Drishti), Bhavat Bhavam,
SAV bindus, and KP cusp sublord directly from `chart_packet`.
"""
from __future__ import annotations

from typing import Any, Dict, List

SIGN_LORDS: Dict[int, str] = {
    1: "Mars", 2: "Venus", 3: "Mercury", 4: "Moon",
    5: "Sun", 6: "Mercury", 7: "Venus", 8: "Mars",
    9: "Jupiter", 10: "Saturn", 11: "Saturn", 12: "Jupiter",
}

SIGN_NAMES: Dict[int, str] = {
    1: "Aries", 2: "Taurus", 3: "Gemini", 4: "Cancer",
    5: "Leo", 6: "Virgo", 7: "Libra", 8: "Scorpio",
    9: "Sagittarius", 10: "Capricorn", 11: "Aquarius", 12: "Pisces",
}

KENDRA_HOUSES = {1, 4, 7, 10}
TRIKONA_HOUSES = {1, 5, 9}
DUSTHANA_HOUSES = {6, 8, 12}
UPACHAYA_HOUSES = {3, 6, 10, 11}

NATURAL_BENEFICS = {"Jupiter", "Venus", "Mercury", "Moon"}
NATURAL_MALEFICS = {"Sun", "Mars", "Saturn", "Rahu", "Ketu"}

# BPHS forward house aspects (1-indexed relative distance from planet's house)
SPECIAL_ASPECTS: Dict[str, List[int]] = {
    "Mars": [4, 7, 8],
    "Jupiter": [5, 7, 9],
    "Saturn": [3, 7, 10],
    "Rahu": [5, 7, 9],
    "Ketu": [5, 7, 9],
}


def house_from_ref(ref_sign: int, target_sign: int) -> int:
    """Return 1..12 house distance from `ref_sign` to `target_sign`."""
    if not (1 <= ref_sign <= 12 and 1 <= target_sign <= 12):
        return 0
    return ((target_sign - ref_sign) % 12) + 1


def get_aspecting_planets(d1: Dict[str, Any], lagna_sign: int, target_house: int) -> List[str]:
    """Return all planets casting BPHS Graha Drishti onto `target_house` (1..12)."""
    aspecting: List[str] = []
    for planet, p_info in d1.items():
        if planet == "Lagna" or not isinstance(p_info, dict):
            continue
        p_sign = int(p_info.get("sign_num") or 0)
        p_house = house_from_ref(lagna_sign, p_sign)
        if not p_house:
            continue
        offsets = SPECIAL_ASPECTS.get(planet, [7])
        hit_houses = {((p_house - 1 + (off - 1)) % 12) + 1 for off in offsets}
        if target_house in hit_houses:
            aspecting.append(planet)
    return aspecting


def extract_house_context(packet: Dict[str, Any], house_num: int) -> Dict[str, Any]:
    """Build standardized BPHS diagnostic context for any house `1..12`."""
    h_idx = max(1, min(12, int(house_num)))
    d1 = packet.get("D1") or {}
    houses = packet.get("houses") or {}
    sav = packet.get("SAV") or {}
    kp_cusps = ((packet.get("plugins") or {}).get("kp") or {}).get("cusps") or {}

    lagna_sign = int((d1.get("Lagna") or {}).get("sign_num") or 0)
    h_info = houses.get(str(h_idx)) or {}
    h_sign = int(h_info.get("sign_num") or 0)

    if not lagna_sign or not h_sign:
        return {"status": "skipped", "house": h_idx, "reason": "missing Lagna or house sign"}

    lord = SIGN_LORDS[h_sign]
    lord_d1 = d1.get(lord) or {}
    lord_sign = int(lord_d1.get("sign_num") or 0)
    lord_house = house_from_ref(lagna_sign, lord_sign)

    bhavat_bhavam_house = ((h_idx - 1 + (h_idx - 1)) % 12) + 1
    bb_sign = int((houses.get(str(bhavat_bhavam_house)) or {}).get("sign_num") or 0)

    occupants: List[str] = list(h_info.get("occupants") or [])
    aspects: List[str] = get_aspecting_planets(d1, lagna_sign, h_idx)
    sav_bindus = int(sav.get(str(h_sign), 0))
    kp_sub = (kp_cusps.get(str(h_idx)) or {}).get("sub_lord", "")

    return {
        "status": "ok",
        "house": h_idx,
        "sign_num": h_sign,
        "sign": SIGN_NAMES[h_sign],
        "lord": lord,
        "lord_d1_sign": SIGN_NAMES.get(lord_sign, ""),
        "lord_d1_house": lord_house,
        "lord_d1_dignity": str(lord_d1.get("dignity", "")),
        "lord_retrograde": bool(lord_d1.get("retrograde", False)),
        "lord_combust": bool(lord_d1.get("combust", False)),
        "occupants": occupants,
        "benefic_occupants": [p for p in occupants if p in NATURAL_BENEFICS],
        "malefic_occupants": [p for p in occupants if p in NATURAL_MALEFICS],
        "aspecting_planets": aspects,
        "benefic_aspects": [p for p in aspects if p in NATURAL_BENEFICS],
        "malefic_aspects": [p for p in aspects if p in NATURAL_MALEFICS],
        "sav_bindus": sav_bindus,
        "bhavat_bhavam": {
            "house": bhavat_bhavam_house,
            "sign": SIGN_NAMES.get(bb_sign, ""),
            "sav_bindus": int(sav.get(str(bb_sign), 0)) if bb_sign else 0,
        },
        "kp_cusp_sub_lord": kp_sub,
    }
