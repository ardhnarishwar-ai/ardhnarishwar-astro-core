"""
plugins/remedy_engine.py
Synthesizes active Dasha + Gochara + Astromedical/BPHS diagnostics into structured
Ayurvedic & Jyotish remediation guidance (including gemstone contraindications).
"""
from __future__ import annotations

from typing import Any, Dict, List

PLANET_REMEDIES: Dict[str, Dict[str, str]] = {
    "Sun": {
        "mantra": "Om Hram Hrim Hraum Sah Suryaya Namah",
        "fasting_day": "Sunday (Satvik / light meal)",
        "gemstone": "Ruby (Manikya)",
        "ayurveda_note": "Support Agni and cardiac/eye vitality without excess Pitta heat.",
    },
    "Moon": {
        "mantra": "Om Shram Shrim Shraum Sah Chandraya Namah",
        "fasting_day": "Monday (fluid & emotional grounding)",
        "gemstone": "Pearl (Moti)",
        "ayurveda_note": "Stabilize mind, sleep rhythm, and Kapha/fluid balance.",
    },
    "Mars": {
        "mantra": "Om Kram Krim Kraum Sah Bhaumaya Namah",
        "fasting_day": "Tuesday",
        "gemstone": "Red Coral (Moonga)",
        "ayurveda_note": "Channel physical energy constructively; avoid inflammatory/spicy excess.",
    },
    "Mercury": {
        "mantra": "Om Bram Brim Braum Sah Budhaya Namah",
        "fasting_day": "Wednesday",
        "gemstone": "Emerald (Panna)",
        "ayurveda_note": "Keep nervous system and digestion steady; avoid mental overload.",
    },
    "Jupiter": {
        "mantra": "Om Gram Grim Graum Sah Gurave Namah",
        "fasting_day": "Thursday",
        "gemstone": "Yellow Sapphire (Pukhraj)",
        "ayurveda_note": "Support liver/metabolic harmony and Sattvic routine.",
    },
    "Venus": {
        "mantra": "Om Dram Drim Draum Sah Shukraya Namah",
        "fasting_day": "Friday",
        "gemstone": "Diamond / White Sapphire",
        "ayurveda_note": "Balance reproductive/endocrine and Kapha/indulgence tendencies.",
    },
    "Saturn": {
        "mantra": "Om Pram Prim Praum Sah Shanaischaraya Namah",
        "fasting_day": "Saturday",
        "gemstone": "Blue Sapphire (Neelam)",
        "ayurveda_note": "Prioritize discipline, joint/Vata care, and unhurried pacing.",
    },
    "Rahu": {
        "mantra": "Om Bhram Bhrim Bhraum Sah Rahave Namah",
        "fasting_day": "Saturday",
        "gemstone": "Hessonite (Gomed)",
        "ayurveda_note": "Reduce erratic habits, screen/mental agitation, and unconventional toxins.",
    },
    "Ketu": {
        "mantra": "Om Sram Srim Sraum Sah Ketave Namah",
        "fasting_day": "Tuesday / Thursday",
        "gemstone": "Cat's Eye (Lehsunia)",
        "ayurveda_note": "Ground scattered focus through breathwork and mindful routine.",
    },
}


def _collect_contraindicated_gems(packet: Dict[str, Any]) -> List[Dict[str, str]]:
    med = packet.get("plugins", {}).get("medical") or {}
    maraka_set = set(med.get("maraka_lords") or [])
    badhaka = med.get("badhaka_lord")
    bphs_h = (packet.get("extra") or {}).get("bphs_houses") or {}

    cautions: List[Dict[str, str]] = []
    seen = set()

    for h_key in ("H6", "H8", "H12"):
        lord = (bphs_h.get(h_key) or {}).get("lord")
        if lord and lord in PLANET_REMEDIES and lord not in seen:
            seen.add(lord)
            cautions.append({
                "planet": lord,
                "gemstone": PLANET_REMEDIES[lord]["gemstone"],
                "reason": f"Lord of Dusthana {h_key} — avoid gemstone unless professionally verified.",
            })

    for m_lord in maraka_set:
        if m_lord in PLANET_REMEDIES and m_lord not in seen:
            seen.add(m_lord)
            cautions.append({
                "planet": m_lord,
                "gemstone": PLANET_REMEDIES[m_lord]["gemstone"],
                "reason": "Classical Maraka lord — avoid casual gemstone wearing.",
            })

    if badhaka and badhaka in PLANET_REMEDIES and badhaka not in seen:
        seen.add(badhaka)
        cautions.append({
            "planet": badhaka,
            "gemstone": PLANET_REMEDIES[badhaka]["gemstone"],
            "reason": "Badhaka lord — caution against obstruction/aggravation.",
        })

    return cautions


def run(packet: Dict[str, Any]) -> Dict[str, Any]:
    v_act = ((packet.get("dasha") or {}).get("vimshottari") or {}).get("active") or {}
    md_lord = (v_act.get("mahadasha") or {}).get("lord") or "Jupiter"
    ad_lord = (v_act.get("antardasha") or {}).get("lord") or md_lord

    primary = PLANET_REMEDIES.get(md_lord, PLANET_REMEDIES["Jupiter"])
    secondary = PLANET_REMEDIES.get(ad_lord, primary)
    gem_cautions = _collect_contraindicated_gems(packet)
    gochara_alerts = (packet.get("plugins", {}).get("gochara") or {}).get("alerts") or []

    general_notes: List[str] = [
        "Astrological & Ayurvedic guidance complements — never replaces — qualified medical diagnosis or lab work.",
    ]
    if gochara_alerts:
        general_notes.append("Align lifestyle & recovery pacing with active Gochara transits.")

    return {
        "status": "ok",
        "active_mahadasha_lord": md_lord,
        "active_antardasha_lord": ad_lord,
        "primary_remedy": {
            "lord": md_lord,
            "mantra": primary["mantra"],
            "fasting_day": primary["fasting_day"],
            "ayurveda_note": primary["ayurveda_note"],
        },
        "sub_period_remedy": {
            "lord": ad_lord,
            "mantra": secondary["mantra"],
            "fasting_day": secondary["fasting_day"],
        },
        "gemstone_contraindications": gem_cautions,
        "notes": general_notes,
    }
