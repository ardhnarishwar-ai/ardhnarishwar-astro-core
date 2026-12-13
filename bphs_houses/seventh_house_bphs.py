"""
bphs_houses/seventh_house_bphs.py
BPHS 7th House (Kalatra Bhava / Primary Maraka, Kidneys/Lower Abdomen & Partnerships) evaluator.
"""
from __future__ import annotations

from typing import Any, Dict, List

from bphs_houses.base_house import DUSTHANA_HOUSES, KENDRA_HOUSES, TRIKONA_HOUSES, extract_house_context


def evaluate_seventh_house(packet: Dict[str, Any]) -> Dict[str, Any]:
    ctx = extract_house_context(packet, 7)
    if ctx.get("status") != "ok":
        return ctx

    notes: List[str] = ["7H is a primary Maraka house in BPHS; evaluate in context of Dasha/Bhukti and overall longevity."]
    h7_h = ctx["lord_d1_house"]

    if h7_h in (KENDRA_HOUSES | TRIKONA_HOUSES):
        notes.append(f"7L {ctx['lord']} in {h7_h}H supports partnerships and relational balance.")
    elif h7_h in DUSTHANA_HOUSES:
        notes.append(f"7L {ctx['lord']} in Dusthana ({h7_h}H): watch partnership friction and lower-abdomen/renal/fluid balance.")

    if ctx["malefic_occupants"] or ctx["malefic_aspects"]:
        notes.append(f"Malefic influence on 7H (Occ: {ctx['malefic_occupants']}, Asp: {ctx['malefic_aspects']}): hydration, pelvic/renal care, and measured dialogue.")

    notes.append(f"7H SAV: {ctx['sav_bindus']} bindus.")
    ctx["bphs_notes"] = notes
    return ctx


evaluate = evaluate_seventh_house
