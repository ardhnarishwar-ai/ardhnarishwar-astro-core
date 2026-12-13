"""
bphs_houses/second_house_bphs.py
BPHS 2nd House (Dhana Bhava / Diet, Speech, Face, Family Wealth & Secondary Maraka) evaluator.
"""
from __future__ import annotations

from typing import Any, Dict, List

from bphs_houses.base_house import DUSTHANA_HOUSES, KENDRA_HOUSES, TRIKONA_HOUSES, extract_house_context


def evaluate_second_house(packet: Dict[str, Any]) -> Dict[str, Any]:
    ctx = extract_house_context(packet, 2)
    if ctx.get("status") != "ok":
        return ctx

    notes: List[str] = ["2H acts as a classical Maraka (longevity-sensitive) house; check Dasha/Bhukti carefully."]
    h2_h = ctx["lord_d1_house"]

    if h2_h in (KENDRA_HOUSES | TRIKONA_HOUSES):
        notes.append(f"2L {ctx['lord']} in {h2_h}H supports wealth accumulation and steady nourishment.")
    elif h2_h in DUSTHANA_HOUSES:
        notes.append(f"2L {ctx['lord']} in Dusthana ({h2_h}H): watch speech strain, diet discipline, or financial leaks.")

    if ctx["malefic_occupants"]:
        notes.append(f"Malefics in 2H ({', '.join(ctx['malefic_occupants'])}): monitor throat/dental/eye area and harsh/rich diet.")
    if ctx["benefic_occupants"] or ctx["benefic_aspects"]:
        notes.append("Benefic support on 2H softens speech/dietary friction.")

    notes.append(f"2H SAV: {ctx['sav_bindus']} bindus (Bhavat Bhavam 3H SAV: {ctx['bhavat_bhavam']['sav_bindus']}).")
    ctx["bphs_notes"] = notes
    return ctx


evaluate = evaluate_second_house
