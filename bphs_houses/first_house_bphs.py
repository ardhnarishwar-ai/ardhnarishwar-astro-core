"""
bphs_houses/first_house_bphs.py
BPHS 1st House (Tanu Bhava / Vitality, Immunity & Constitution) evaluator.
"""
from __future__ import annotations

from typing import Any, Dict, List

from bphs_houses.base_house import (
    DUSTHANA_HOUSES,
    KENDRA_HOUSES,
    TRIKONA_HOUSES,
    extract_house_context,
)


def evaluate_first_house(packet: Dict[str, Any]) -> Dict[str, Any]:
    ctx = extract_house_context(packet, 1)
    if ctx.get("status") != "ok":
        return ctx

    score = 50
    notes: List[str] = []

    if ctx["sav_bindus"] >= 30:
        score += 12
        notes.append(f"Strong Lagna SAV ({ctx['sav_bindus']} bindus) indicates resilient physical constitution.")
    elif ctx["sav_bindus"] < 25:
        score -= 10
        notes.append(f"Low Lagna SAV ({ctx['sav_bindus']} bindus) calls for proactive vitality & immunity care.")

    ll_h = ctx["lord_d1_house"]
    if ll_h in (KENDRA_HOUSES | TRIKONA_HOUSES):
        score += 15
        notes.append(f"Lagna Lord {ctx['lord']} in Kendra/Trikona ({ll_h}H) fortifies overall health and recovery.")
    elif ll_h in DUSTHANA_HOUSES:
        score -= 15
        notes.append(f"Lagna Lord {ctx['lord']} in Dusthana ({ll_h}H): monitor chronic stress/fatigue cycles.")

    if ctx["benefic_occupants"] or ctx["benefic_aspects"]:
        score += 10
        notes.append(f"Benefic protection on Lagna (Occ: {ctx['benefic_occupants']}, Asp: {ctx['benefic_aspects']}).")

    if ctx["malefic_occupants"] or ctx["malefic_aspects"]:
        score -= 8
        notes.append(f"Malefic influence on Lagna (Occ: {ctx['malefic_occupants']}, Asp: {ctx['malefic_aspects']}): watch head/nervous tension.")

    ctx["strength_score"] = max(0, min(100, score))
    ctx["bphs_notes"] = notes
    return ctx


evaluate = evaluate_first_house
