"""
bphs_houses/third_house_bphs.py
BPHS 3rd House (Sahaja Bhava / Courage, Effort, Shoulders/Arms & Upachaya Drive) evaluator.
"""
from __future__ import annotations

from typing import Any, Dict, List

from bphs_houses.base_house import UPACHAYA_HOUSES, extract_house_context


def evaluate_third_house(packet: Dict[str, Any]) -> Dict[str, Any]:
    ctx = extract_house_context(packet, 3)
    if ctx.get("status") != "ok":
        return ctx

    notes: List[str] = []
    h3_h = ctx["lord_d1_house"]

    if h3_h in UPACHAYA_HOUSES:
        notes.append(f"3L {ctx['lord']} in Upachaya ({h3_h}H) strengthens self-effort and resilience with time.")
    else:
        notes.append(f"3L {ctx['lord']} in {h3_h}H shapes initiative and communication drive.")

    if ctx["malefic_occupants"]:
        notes.append(f"Malefics in 3H ({', '.join(ctx['malefic_occupants'])}) boost grit; guard shoulders, neck, or nervous tension.")
    if ctx["benefic_occupants"] or ctx["benefic_aspects"]:
        notes.append("Benefic influence on 3H brings supportive siblings/peers and measured communication.")

    notes.append(f"3H SAV: {ctx['sav_bindus']} bindus.")
    ctx["bphs_notes"] = notes
    return ctx


evaluate = evaluate_third_house
