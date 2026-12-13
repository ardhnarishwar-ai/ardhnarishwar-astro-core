"""
plugins/medical_astro.py
Astromedical evaluator: Trik (6/8/12) load, Maraka & Badhaka diagnostics,
Balarishta screening, and Tridosha (Vata/Pitta/Kapha) Prakriti constitution.
"""
from __future__ import annotations

from typing import Any, Dict, List

SIGN_LORDS: Dict[int, str] = {
    1: "Mars", 2: "Venus", 3: "Mercury", 4: "Moon",
    5: "Sun", 6: "Mercury", 7: "Venus", 8: "Mars",
    9: "Jupiter", 10: "Saturn", 11: "Saturn", 12: "Jupiter",
}

SIGN_DOSHA: Dict[int, str] = {
    1: "Pitta", 5: "Pitta", 9: "Pitta",
    2: "Kapha", 6: "Vata", 10: "Vata",
    3: "Vata", 7: "Vata", 11: "Vata",
    4: "Kapha", 8: "Pitta", 12: "Kapha",
}

NATURAL_MALEFICS = {"Sun", "Mars", "Saturn", "Rahu", "Ketu"}


def _house_of_sign(lagna_sign: int, target_sign: int) -> int:
    if not lagna_sign or not target_sign:
        return 0
    return ((target_sign - lagna_sign) % 12) + 1


def _badhaka_house(lagna_sign: int) -> int:
    mod = lagna_sign % 3
    if mod == 1:
        return 11
    if mod == 2:
        return 9
    return 7


def run(packet: Dict[str, Any]) -> Dict[str, Any]:
    d1 = packet.get("D1") or {}
    houses = packet.get("houses") or {}
    sav = packet.get("SAV") or {}
    lagna_sign = int(d1.get("Lagna", {}).get("sign_num") or 0)
    if not lagna_sign:
        return {"status": "skipped", "reason": "missing Lagna sign_num"}

    trik_report: Dict[str, Any] = {}
    trik_occupants_total = 0
    for h_num in (6, 8, 12):
        h_info = houses.get(str(h_num)) or {}
        s_num = int(h_info.get("sign_num") or 0)
        lord = SIGN_LORDS.get(s_num, "")
        lord_sign = int(d1.get(lord, {}).get("sign_num") or 0)
        lord_house = _house_of_sign(lagna_sign, lord_sign)
        occs = h_info.get("occupants") or []
        trik_occupants_total += len(occs)
        trik_report[f"H{h_num}"] = {
            "sign": h_info.get("sign", ""),
            "lord": lord,
            "lord_placed_in_house": lord_house,
            "occupants": occs,
            "sav_bindus": int(sav.get(str(s_num), 0)) if s_num else 0,
        }

    h2_sign = int((houses.get("2") or {}).get("sign_num") or 0)
    h7_sign = int((houses.get("7") or {}).get("sign_num") or 0)
    badhaka_h = _badhaka_house(lagna_sign)
    badhaka_sign = int((houses.get(str(badhaka_h)) or {}).get("sign_num") or 0)
    maraka_lords = list(dict.fromkeys([SIGN_LORDS.get(h2_sign, ""), SIGN_LORDS.get(h7_sign, "")]))
    badhaka_lord = SIGN_LORDS.get(badhaka_sign, "")

    moon_info = d1.get("Moon") or {}
    moon_sign = int(moon_info.get("sign_num") or 0)
    moon_house = _house_of_sign(lagna_sign, moon_sign)
    moon_occupants = (houses.get(str(moon_house)) or {}).get("occupants") or []
    malefics_with_moon = [p for p in moon_occupants if p in NATURAL_MALEFICS]

    balarishta_flags: List[str] = []
    if moon_house in (6, 8, 12):
        balarishta_flags.append(f"Moon in Trik house ({moon_house}H)")
    if malefics_with_moon:
        balarishta_flags.append(f"Moon conjunct malefics: {', '.join(malefics_with_moon)}")
    if str(moon_info.get("dignity", "")).lower() in ("debilitated", "neecha"):
        balarishta_flags.append("Moon debilitated in D1")

    dosha_weights = {"Vata": 0.0, "Pitta": 0.0, "Kapha": 0.0}
    sun_sign = int((d1.get("Sun") or {}).get("sign_num") or 0)
    for s_num, weight in ((lagna_sign, 40.0), (moon_sign, 35.0), (sun_sign, 25.0)):
        d_type = SIGN_DOSHA.get(s_num)
        if d_type:
            dosha_weights[d_type] += weight
    dominant_dosha = max(dosha_weights, key=lambda k: dosha_weights[k])

    return {
        "status": "ok",
        "trik_houses": trik_report,
        "trik_occupant_count": trik_occupants_total,
        "maraka_lords": [m for m in maraka_lords if m],
        "badhaka_house": badhaka_h,
        "badhaka_lord": badhaka_lord,
        "balarishta": {
            "flag_count": len(balarishta_flags),
            "flags": balarishta_flags,
        },
        "prakriti_dosha": {
            "scores": dosha_weights,
            "dominant": dominant_dosha,
        },
    }
