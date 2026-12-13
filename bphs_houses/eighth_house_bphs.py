"""
bphs_houses/eighth_house_bphs.py
BPHS 8th House (Randhra Bhava / Chronic Vulnerability, Surgery & Longevity) evaluator.
"""
from __future__ import annotations

from typing import Any, Dict, List

from bphs_houses.base_house import DUSTHANA_HOUSES, extract_house_context


def evaluate_eighth_house(packet: Dict[str, Any]) -> Dict[str, Any]:
    ctx = extract_house_context(packet, 8)
    if ctx.get("status") != "ok":
        return ctx

    notes: List[str] = []
    ll_h = ctx["lord_d1_house"]

    sarala_yoga = ll_h in DUSTHANA_HOUSES
    if sarala_yoga:
        notes.append(f"Sarala Vipareeta Raja Yoga: 8L {ctx['lord']} in {ll_h}H protects longevity and sudden crisis recovery.")

    if "Saturn" in ctx["occupants"] or "Saturn" in ctx["aspecting_planets"]:
        notes.append("Saturn connection to 8H supports longevity (Ayushkaraka), though chronic/Vata pacing is needed.")

    if ctx["malefic_occupants"]:
        notes.append(f"Malefics in 8H ({', '.join(ctx['malefic_occupants'])}): caution around sudden inflammation, injuries, or surgical triggers.")
    if ctx["benefic_aspects"]:
        notes.append(f"Benefic aspect on 8H ({', '.join(ctx['benefic_aspects'])}) cushions chronic health risks.")

    if ctx["sav_bindus"] >= 30:
        notes.append(f"High 8H SAV ({ctx['sav_bindus']} bindus) supports longevity and transformative resilience.")
    elif ctx["sav_bindus"] < 24:
        notes.append(f"Low 8H SAV ({ctx['sav_bindus']} bindus) reduces sudden hidden obstacles.")

    ctx["sarala_vipareeta_yoga"] = sarala_yoga
    ctx["bphs_notes"] = notes
    return ctx


evaluate = evaluate_eighth_house
