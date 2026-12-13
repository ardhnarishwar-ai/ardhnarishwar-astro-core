"""
bphs_houses/fifth_house_bphs.py
BPHS 5th House (Putra Bhava / Digestion-Stomach, Purva Punya, Creativity & Mantra) evaluator.
"""
from __future__ import annotations

from typing import Any, Dict, List

from bphs_houses.base_house import DUSTHANA_HOUSES, KENDRA_HOUSES, TRIKONA_HOUSES, extract_house_context


def evaluate_fifth_house(packet: Dict[str, Any]) -> Dict[str, Any]:
    ctx = extract_house_context(packet, 5)
    if ctx.get("status") != "ok":
        return ctx

    notes: List[str] = []
    h5_h = ctx["lord_d1_house"]

    if h5_h in TRIKONA_HOUSES or h5_h in KENDRA_HOUSES:
        notes.append(f"5L {ctx['lord']} in {h5_h}H supports Purva Punya, creative clarity, and digestive/metabolic intelligence.")
    elif h5_h in DUSTHANA_HOUSES:
        notes.append(f"5L {ctx['lord']} in Dusthana ({h5_h}H): pay close attention to upper abdomen/digestion (Agni) and mental over-strain.")

    if ctx["malefic_occupants"]:
        notes.append(f"Malefics in 5H ({', '.join(ctx['malefic_occupants'])}): watch acidity/heat/stomach sensitivity; steady Mantra/meditation helps.")
    if ctx["benefic_occupants"] or ctx["benefic_aspects"]:
        notes.append("Benefic grace on 5H strengthens protective intuition and creative output.")

    notes.append(f"5H SAV: {ctx['sav_bindus']} bindus.")
    ctx["bphs_notes"] = notes
    return ctx


evaluate = evaluate_fifth_house
