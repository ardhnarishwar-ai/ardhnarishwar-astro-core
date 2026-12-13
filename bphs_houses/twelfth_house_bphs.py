"""
bphs_houses/twelfth_house_bphs.py
BPHS 12th House (Vyaya / Hospitalization / Foreign Residence / Moksha Bhava) evaluator.
Consumes `chart_packet` (D1, D9, D12, SAV 1-12, Karakamsa, KP 12th Cusp Sub Lord).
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

NATURAL_MALEFICS = {"Sun", "Mars", "Saturn", "Rahu", "Ketu"}
NATURAL_BENEFICS = {"Jupiter", "Venus", "Mercury", "Moon"}


def _house_from_lagna(lagna_sign: int, target_sign: int) -> int:
    if not lagna_sign or not target_sign:
        return 0
    return ((target_sign - lagna_sign) % 12) + 1


def evaluate_twelfth_house(packet: Dict[str, Any]) -> Dict[str, Any]:
    d1 = packet.get("D1") or {}
    d9 = packet.get("D9") or (packet.get("vargas") or {}).get("D9") or {}
    houses = packet.get("houses") or {}
    sav = packet.get("SAV") or {}
    karakamsa = packet.get("karakamsa") or {}
    kp_cusps = ((packet.get("plugins") or {}).get("kp") or {}).get("cusps") or {}

    lagna_sign = int((d1.get("Lagna") or {}).get("sign_num") or 0)
    h12 = houses.get("12") or {}
    h12_sign = int(h12.get("sign_num") or 0)
    if not lagna_sign or not h12_sign:
        return {"status": "skipped", "reason": "missing Lagna or 12th house sign"}

    h12_lord = SIGN_LORDS[h12_sign]
    h12_lord_d1 = d1.get(h12_lord) or {}
    h12_lord_sign = int(h12_lord_d1.get("sign_num") or 0)
    h12_lord_house = _house_from_lagna(lagna_sign, h12_lord_sign)

    occupants: List[str] = h12.get("occupants") or []
    sav_bindus = int(sav.get(str(h12_sign), 0))
    h11_sign = int((houses.get("11") or {}).get("sign_num") or 0)
    h11_sav = int(sav.get(str(h11_sign), 0)) if h11_sign else 0

    ketu_sign = int((d1.get("Ketu") or {}).get("sign_num") or 0)
    ketu_house = _house_from_lagna(lagna_sign, ketu_sign)
    kk_sign = int(karakamsa.get("sign_num") or 0)
    kk_12th_sign = ((kk_sign - 1 + 11) % 12) + 1 if kk_sign else 0
    planets_in_kk_12th = [
        p for p, s_num in d9.items() if p != "Lagna" and int(s_num or 0) == kk_12th_sign
    ] if kk_12th_sign else []

    kp_12_sub = (kp_cusps.get("12") or {}).get("sub_lord", "")

    notes: List[str] = []
    vipareeta_vimala = h12_lord_house in {6, 8, 12}
    if vipareeta_vimala:
        notes.append(f"Vimala Vipareeta Raja Yoga: 12L {h12_lord} placed in {h12_lord_house}H (protection during crises/hospitalization).")

    if sav_bindus > h11_sav and h11_sav > 0:
        notes.append(f"Expenditure Alert: 12H SAV ({sav_bindus}) exceeds 11H gains SAV ({h11_sav}).")
    elif sav_bindus <= 25:
        notes.append(f"Controlled Vyaya: Low 12H SAV ({sav_bindus} bindus) curbs wasteful losses.")

    malefics_in_12 = [p for p in occupants if p in NATURAL_MALEFICS]
    benefics_in_12 = [p for p in occupants if p in NATURAL_BENEFICS]

    if malefics_in_12:
        notes.append(f"Malefics in 12H ({', '.join(malefics_in_12)}): monitor sleep quality, feet/left eye, and hospital/isolation periods.")
    if benefics_in_12:
        notes.append(f"Benefics in 12H ({', '.join(benefics_in_12)}): supports charitable expenses, ashram/retreat, or comfortable foreign stay.")

    if h12_lord_house in {4, 7, 9, 10} or "Rahu" in occupants:
        notes.append("Foreign / Distant Residence indicator active (12L in Kendra/9H or Rahu in 12H).")

    if ketu_house == 12 or "Ketu" in planets_in_kk_12th:
        notes.append("Strong Moksha / Tapasya signature (Ketu in 12H or 12th from Karakamsa in D9).")

    return {
        "status": "ok",
        "house": 12,
        "sign_num": h12_sign,
        "sign": SIGN_NAMES[h12_sign],
        "lord": h12_lord,
        "lord_d1_house": h12_lord_house,
        "occupants": occupants,
        "sav_bindus": sav_bindus,
        "sav_11th_comparison": {"h11_sav": h11_sav, "h12_sav": sav_bindus},
        "vipareeta_vimala_yoga": vipareeta_vimala,
        "moksha_axis": {
            "ketu_d1_house": ketu_house,
            "karakamsa_12th_sign": SIGN_NAMES.get(kk_12th_sign, ""),
            "d9_planets_in_kk_12th": planets_in_kk_12th,
        },
        "kp_12th_cusp_sub_lord": kp_12_sub,
        "bphs_notes": notes,
    }
