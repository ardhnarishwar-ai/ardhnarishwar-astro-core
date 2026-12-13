"""
plugins/medical_astro.py
Astromedical evaluator: Trik (6/8/12) load, Maraka & Badhaka diagnostics,
Balarishta screening, Tridosha Prakriti, Amsa/Pinda Ayu longevity, and Ishta/Kashta Phala.
"""
from __future__ import annotations

import math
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
CLASSICAL_SEVEN = ("Sun", "Moon", "Mars", "Mercury", "Jupiter", "Venus", "Saturn")

# Exaltation longitudes (degrees) for Uccha Bala & Pinda Ayu
EXALTATION_LON: Dict[str, float] = {
    "Sun": 10.0, "Moon": 33.0, "Mars": 298.0, "Mercury": 165.0,
    "Jupiter": 95.0, "Venus": 357.0, "Saturn": 200.0,
}

# Classical Pinda Ayu maximum years (BPHS)
PINDA_MAX_YEARS: Dict[str, float] = {
    "Sun": 19.0, "Moon": 25.0, "Mars": 15.0, "Mercury": 12.0,
    "Jupiter": 15.0, "Venus": 21.0, "Saturn": 20.0,
}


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


def _angular_diff(a: float, b: float) -> float:
    diff = abs((a - b) % 360.0)
    return 360.0 - diff if diff > 180.0 else diff


def _compute_ishta_kashta(d1: Dict[str, Any], shadbala: Dict[str, Any]) -> Dict[str, Any]:
    """Compute Ishta Phala & Kashta Phala (0-60 scale) for the 7 classical planets."""
    sb_planets = (shadbala.get("planets") if isinstance(shadbala, dict) else {}) or {}
    out: Dict[str, Any] = {}
    for p in CLASSICAL_SEVEN:
        p_info = d1.get(p) or {}
        lon = float(p_info.get("longitude") or 0.0)
        exalt = EXALTATION_LON[p]
        deb = (exalt + 180.0) % 360.0
        # Uccha Rashmi / Uccha Bala (0..60)
        uccha_bala = _angular_diff(lon, deb) / 3.0

        # Cheshta Bala fallback from shadbala if available, else retrograde/neutral estimate
        sb_entry = sb_planets.get(p) or {}
        cheshta = sb_entry.get("cheshta_bala") or sb_entry.get("cheshta")
        if cheshta is None:
            cheshta = 45.0 if p_info.get("retrograde") else 30.0
        cheshta_bala = max(0.0, min(60.0, float(cheshta)))

        ishta = math.sqrt(max(0.0, uccha_bala * cheshta_bala))
        kashta = math.sqrt(max(0.0, (60.0 - uccha_bala) * (60.0 - cheshta_bala)))
        out[p] = {
            "uccha_bala": round(uccha_bala, 2),
            "cheshta_bala": round(cheshta_bala, 2),
            "ishta_phala": round(ishta, 2),
            "kashta_phala": round(kashta, 2),
            "net_score": round(ishta - kashta, 2),
        }
    return out


def _compute_ayu_estimates(d1: Dict[str, Any], lagna_sign: int) -> Dict[str, Any]:
    """Compute Amsa Ayu (Navamsha-based) and Pinda Ayu (Exaltation-arc based) longevity estimates."""
    amsa_contributions: Dict[str, float] = {}
    pinda_contributions: Dict[str, float] = {}

    for body in ("Lagna",) + CLASSICAL_SEVEN:
        info = d1.get(body) or {}
        lon = float(info.get("longitude") or 0.0)
        # Amsa Ayu: 1 Navamsha = 3°20' (3.3333°); total navamshas from 0° Aries modulo 12
        total_navamshas = lon / (360.0 / 108.0)
        raw_amsa = total_navamshas % 12.0
        if raw_amsa == 0.0:
            raw_amsa = 12.0
        # Basic Harana (combust / enemy / debilitation reduction)
        factor = 1.0
        if body != "Lagna":
            if info.get("combust") and body not in ("Venus", "Saturn"):
                factor *= 0.5
            if str(info.get("dignity", "")).lower() in ("debilitated", "neecha"):
                factor *= 0.5
        amsa_contributions[body] = round(raw_amsa * factor, 2)

        if body in PINDA_MAX_YEARS:
            deb = (EXALTATION_LON[body] + 180.0) % 360.0
            arc_from_deb = _angular_diff(lon, deb)  # 0..180
            # At exaltation (180° from deb) -> full Pinda; at debilitation (0°) -> half Pinda
            raw_pinda = PINDA_MAX_YEARS[body] * (0.5 + 0.5 * (arc_from_deb / 180.0))
            pinda_contributions[body] = round(raw_pinda * factor, 2)

    amsa_total = round(sum(amsa_contributions.values()), 2)
    pinda_total = round(sum(pinda_contributions.values()), 2)
    return {
        "amsa_ayu_years": amsa_total,
        "pinda_ayu_years": pinda_total,
        "amsa_breakdown": amsa_contributions,
        "pinda_breakdown": pinda_contributions,
        "note": "Mathematical BPHS Amsa/Pinda Ayu estimates with combustion/debilitation Harana.",
    }


def run(packet: Dict[str, Any]) -> Dict[str, Any]:
    d1 = packet.get("D1") or {}
    houses = packet.get("houses") or {}
    sav = packet.get("SAV") or {}
    shadbala = packet.get("shadbala") or {}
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
        "ayu_estimates": _compute_ayu_estimates(d1, lagna_sign),
        "ishta_kashta_phala": _compute_ishta_kashta(d1, shadbala),
    }
