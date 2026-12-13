"""
bphs_houses/fourth_house_bphs.py
BPHS 4th House (Sukha Bhava / Chest, Heart, Lungs, Emotional Peace & Home) evaluator.
"""
from __future__ import annotations

from typing import Any, Dict, List

from bphs_houses.base_house import DUSTHANA_HOUSES, KENDRA_HOUSES, TRIKONA_HOUSES, extract_house_context


def evaluate_fourth_house(packet: Dict[str, Any]) -> Dict[str, Any]:
    ctx = extract_house_context(packet, 4)
    if ctx.get("status") != "ok":
        return ctx

    notes: List[str] = []
    h4_h = ctx["lord_d1_house"]

    if h4_h in (KENDRA_HOUSES | TRIKONA_HOUSES):
        notes.append(f"4L {ctx['lord']} in {h4_h}H supports domestic peace, emotional stability, and cardio-respiratory balance.")
    elif h4_h in DUSTHANA_HOUSES:
        notes.append(f"4L {ctx['lord']} in Dusthana ({h4_h}H): watch chest/lung/emotional stress and home-environment peace.")

    if ctx["malefic_occupants"] or ctx["malefic_aspects"]:
        notes.append(f"Malefic pressure on 4H (Occ: {ctx['malefic_occupants']}, Asp: {ctx['malefic_aspects']}): prioritize rest, breathwork, and chest/heart care.")
    if ctx["benefic_occupants"] or ctx["benefic_aspects"]:
        notes.append("Benefic touch on 4H nurtures inner calm and domestic comfort.")

    notes.append(f"4H SAV: {ctx['sav_bindus']} bindus.")
    ctx["bphs_notes"] = notes
    return ctx


evaluate = evaluate_fourth_house
