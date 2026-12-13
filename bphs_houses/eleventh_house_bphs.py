"""
bphs_houses/eleventh_house_bphs.py
BPHS 11th House (Labha Bhava / Gains, Left Ear/Ankles, Networks & Fulfillment) evaluator.
"""
from __future__ import annotations

from typing import Any, Dict, List

from bphs_houses.base_house import DUSTHANA_HOUSES, KENDRA_HOUSES, TRIKONA_HOUSES, UPACHAYA_HOUSES, extract_house_context


def evaluate_eleventh_house(packet: Dict[str, Any]) -> Dict[str, Any]:
    ctx = extract_house_context(packet, 11)
    if ctx.get("status") != "ok":
        return ctx

    notes: List[str] = []
    h11_h = ctx["lord_d1_house"]

    if h11_h in (UPACHAYA_HOUSES | KENDRA_HOUSES | TRIKONA_HOUSES):
        notes.append(f"11L {ctx['lord']} in {h11_h}H supports steady gains, goal completion, and social/professional networks.")
    elif h11_h in DUSTHANA_HOUSES:
        notes.append(f"11L {ctx['lord']} in Dusthana ({h11_h}H): watch irregular cashflow/returns and ankles/circulatory strain.")

    notes.append(f"11H SAV: {ctx['sav_bindus']} bindus.")
    ctx["bphs_notes"] = notes
    return ctx


evaluate = evaluate_eleventh_house
