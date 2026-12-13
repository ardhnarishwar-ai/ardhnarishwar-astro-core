"""
bphs_houses/sixth_house_bphs.py
BPHS 6th House (Roga Bhava / Acute Disease, Digestion & Immunity) evaluator.
"""
from __future__ import annotations

from typing import Any, Dict, List

from bphs_houses.base_house import DUSTHANA_HOUSES, extract_house_context


def evaluate_sixth_house(packet: Dict[str, Any]) -> Dict[str, Any]:
    ctx = extract_house_context(packet, 6)
    if ctx.get("status") != "ok":
        return ctx

    notes: List[str] = []
    ll_h = ctx["lord_d1_house"]

    harsha_yoga = ll_h in DUSTHANA_HOUSES
    if harsha_yoga:
        notes.append(f"Harsha Vipareeta Raja Yoga: 6L {ctx['lord']} in {ll_h}H grants strong disease-fighting recovery.")

    if ctx["malefic_occupants"]:
        notes.append(f"Malefics in 6H ({', '.join(ctx['malefic_occupants'])}) act as Upachaya fighters, conquering acute ailments over time.")
    if ctx["benefic_occupants"]:
        notes.append(f"Benefics in 6H ({', '.join(ctx['benefic_occupants'])}) soften conflicts but watch metabolic/sugar/digestive balance.")

    if ctx["sav_bindus"] >= 30:
        notes.append(f"High 6H SAV ({ctx['sav_bindus']} bindus) indicates strong competitive stamina and immune response.")
    elif ctx["sav_bindus"] < 25:
        notes.append(f"Low 6H SAV ({ctx['sav_bindus']} bindus) keeps acute disease triggers relatively mild.")

    ctx["harsha_vipareeta_yoga"] = harsha_yoga
    ctx["bphs_notes"] = notes
    return ctx


evaluate = evaluate_sixth_house
