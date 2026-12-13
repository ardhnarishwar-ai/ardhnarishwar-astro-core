"""
bphs_houses/ninth_house_bphs.py
BPHS 9th House (Bhagya Bhava / Dharma, Fortune, Hips/Thighs & Higher Guidance) evaluator.
"""
from __future__ import annotations

from typing import Any, Dict, List

from bphs_houses.base_house import DUSTHANA_HOUSES, KENDRA_HOUSES, TRIKONA_HOUSES, extract_house_context


def evaluate_ninth_house(packet: Dict[str, Any]) -> Dict[str, Any]:
    ctx = extract_house_context(packet, 9)
    if ctx.get("status") != "ok":
        return ctx

    notes: List[str] = []
    h9_h = ctx["lord_d1_house"]

    if h9_h in (TRIKONA_HOUSES | KENDRA_HOUSES):
        notes.append(f"9L {ctx['lord']} in {h9_h}H anchors Dharmic fortune, mentor guidance, and protective resilience.")
    elif h9_h in DUSTHANA_HOUSES:
        notes.append(f"9L {ctx['lord']} in Dusthana ({h9_h}H): watch hips/sciatica/thighs and maintain steady faith/routine.")

    if ctx["benefic_occupants"] or ctx["benefic_aspects"]:
        notes.append("Benefic presence/aspect on 9H acts as a strong Dharmic shield.")

    notes.append(f"9H SAV: {ctx['sav_bindus']} bindus.")
    ctx["bphs_notes"] = notes
    return ctx


evaluate = evaluate_ninth_house
