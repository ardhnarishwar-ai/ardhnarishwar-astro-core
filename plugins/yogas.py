#!/usr/bin/env python3
"""
plugins/yogas.py
Evaluates 170 classical Parashari/Jaimini Natal Yogas & Raaja Yoga pairs
across both D1 (Rashi) and D9 (Navamsa) to filter truly fructifying yogas.
"""

from __future__ import annotations

import re
import sys
from pathlib import Path
from typing import Any, Dict, List, Set

VENDOR_PATH = Path(__file__).resolve().parent.parent / "vendors" / "vedic-astrology-toolkit"
if str(VENDOR_PATH) not in sys.path:
    sys.path.insert(0, str(VENDOR_PATH))

from vedic_toolkit import yogas as _vt_yogas  # noqa: E402

YOGA_EFFECTS: Dict[str, str] = {
    "vosi": "Planets in 12th from Sun: sharp intellect, administrative skill, charitable nature, and steady self-reliance.",
    "vesi": "Planets in 2nd from Sun: balanced speech, truthful conduct, steady wealth accumulation, and practical wisdom.",
    "ubhayachari": "Planets flanking both 2nd & 12th from Sun: regal poise, strong resilience, and broad support.",
    "amala": "Natural benefic in 10th from Lagna/Moon: spotless reputation, ethical leadership, lasting honor, and career goodwill.",
    "gajakesari": "Jupiter in Kendra from Moon: high intelligence, respected public standing, protective grace, and lasting prosperity.",
    "budhaditya": "Sun-Mercury conjunction: analytical sharpness, articulate communication, and recognition in advisory/intellectual work.",
    "chandra_mangala": "Moon-Mars association: financial drive, enterprise, and courageous resource generation (requires emotional pacing).",
    "hamsa": "Pancha Mahapurusha (Jupiter): spiritual wisdom, moral authority, teaching/counseling mastery, and righteous living.",
    "malavya": "Pancha Mahapurusha (Venus): refined aesthetics, domestic harmony, magnetism, and material comforts.",
    "ruchaka": "Pancha Mahapurusha (Mars): decisive courage, command over challenges, vitality, and leadership.",
    "bhadra": "Pancha Mahapurusha (Mercury): sharp business/analytical acumen, eloquence, and strategic adaptability.",
    "sasa": "Pancha Mahapurusha (Saturn): disciplined endurance, institutional authority, and mass leadership over time.",
    "daama": "Sankhya Yoga (planets across 6 signs): generous spirit, helpfulness, leadership in community/service, and steady assets.",
    "pasha": "Sankhya Yoga (planets across 5 signs): strong social/family bonding, resourcefulness, and structured responsibilities.",
    "kedara": "Sankhya Yoga (planets across 4 signs): grounded stability, productive work ethic, and support to dependents.",
    "shoola": "Sankhya Yoga (planets across 3 signs): intense focus, competitive grit, and triumph through perseverance.",
    "yuga": "Sankhya Yoga (planets across 2 signs): dual-focus lifestyle; benefits from conscious balance between duty and detachment.",
    "gola": "Sankhya Yoga (planets in 1 sign): concentrated karmic focus in one life domain; rewards disciplined specialization.",
    "basic_raaja": "Kendra-Trikona Lord Combination: rise in status, authority, and timely dharmic support during active Dasha.",
    "advanced_raaja": "Special Classical Raaja Yoga: elevated leadership, recognition, and fulfillment of major life goals in Dashas.",
    "dhana": "Classical Wealth Combination: strong capacity for asset building, financial recovery, and sustained abundance.",
    "vipareeta": "Vipareeta Raaja Yoga (Trik lords in Trik): sudden rise, resilience, and gains emerging after overcoming adversity.",
    "kemadruma": "Isolated Moon (no flanking planets): periods of inward solitude or self-made struggle; mitigated by Kendra planets.",
    "shakata": "Moon in 6th/8th from Jupiter: periodic fluctuations in fortune; stabilized through disciplined routines and patience.",
    "daridra": "Affliction/Trik placement of wealth/fortune lords: requires prudent financial planning, debt control, and Dasha remedies.",
}


def _format_yoga_title(raw_name: str) -> str:
    clean = raw_name.strip()
    m_adv = re.match(r"^advanced_raaja_(\d+)$", clean, flags=re.I)
    if m_adv:
        return f"Advanced Raaja Yoga (Rule #{int(m_adv.group(1))})"
    m_dar = re.match(r"^daridra_(\d+)$", clean, flags=re.I)
    if m_dar:
        return f"Daridra Yoga (House {int(m_dar.group(1))} Lord)"
    if clean.lower() == "basic_raaja":
        return "Basic Raaja Yoga (Kendra-Trikona Link)"
    return clean.replace("_", " ").title()


def _describe_yoga(raw_name: str, category: str) -> str:
    key = raw_name.strip().lower()
    if key in YOGA_EFFECTS:
        return YOGA_EFFECTS[key]
    for prefix, desc in YOGA_EFFECTS.items():
        if key.startswith(prefix):
            return desc
    cat = (category or "").lower()
    if "raaja" in cat:
        return "Classical Raaja Yoga: confers status, authority, and progressive success during connected planetary Dashas."
    if "dhana" in cat:
        return "Classical Dhana Yoga: supports wealth generation, financial stability, and resource growth."
    if "mahapurusha" in cat:
        return "Pancha Mahapurusha Yoga: strengthens core personality traits, leadership, and enduring accomplishment."
    if "sankhya" in cat:
        return "Classical Sankhya Yoga: shapes overall life temperament, social orientation, and resource distribution."
    if "luminary" in cat or "solar" in cat or "lunar" in cat:
        return "Solar/Lunar Yoga: influences vitality, mental clarity, public reputation, and emotional resilience."
    if "daridra" in cat or "arishta" in cat:
        return "Classical Challenging Yoga: signals financial/health caution during afflicted Dashas; balanced by benefic aspects."
    return "Classical Parashari Yoga: activates specific house/planetary themes during its governing Dasha-Bhukti."


def _extract_participants(cond: Dict[str, Any], raaja_pairs: List[List[str]], raw_name: str) -> List[str]:
    parts = cond.get("participants") or cond.get("planets") or []
    if not parts and isinstance(cond.get("pair"), (list, tuple)):
        parts = list(cond["pair"])
    if not parts and "raaja" in raw_name.lower() and raaja_pairs:
        flat: List[str] = []
        for pair in raaja_pairs:
            for p in pair:
                if p not in flat:
                    flat.append(p)
        parts = flat
    return [str(p) for p in parts if p]


def _build_d9_synthetic_longitudes(packet: Dict[str, Any], d1_longitudes: Dict[str, float]) -> Dict[str, float]:
    """Project D9 Rashi placements into 0-360° longitudes so D1 catalog rules can audit Navamsa."""
    d9 = (packet.get("vargas") or {}).get("D9") or packet.get("D9") or {}
    d9_longs: Dict[str, float] = {}
    for body, lon in d1_longitudes.items():
        lookup_key = "Lagna" if body == "Asc" else body
        d9_sign = d9.get(lookup_key)
        if isinstance(d9_sign, int) and 1 <= d9_sign <= 12:
            # Preserve exact Navamsa arc offset ((lon * 9) % 30) inside the D9 sign
            offset = (lon * 9.0) % 30.0
            d9_longs[body] = ((d9_sign - 1) * 30.0) + offset
        else:
            d9_longs[body] = (lon * 9.0) % 360.0
    if "Asc" not in d9_longs and "Lagna" in d9_longs:
        d9_longs["Asc"] = d9_longs["Lagna"]
    return d9_longs


def _d9_supported_bodies(packet: Dict[str, Any]) -> Set[str]:
    """Identify bodies that are Vargottama or placed in D9 Kendra/Trikona (1,4,5,7,9,10)."""
    d1 = packet.get("D1") or {}
    d9 = (packet.get("vargas") or {}).get("D9") or packet.get("D9") or {}
    d9_lagna_sign = d9.get("Lagna") or d9.get("Asc")
    supported: Set[str] = set()
    for body, d9_sign in d9.items():
        if body in ("Lagna", "Asc") or not isinstance(d9_sign, int):
            continue
        d1_sign = (d1.get(body) or {}).get("sign_num")
        if d1_sign and d1_sign == d9_sign:
            supported.add(body)
        if isinstance(d9_lagna_sign, int) and 1 <= d9_lagna_sign <= 12:
            d9_house = ((d9_sign - d9_lagna_sign) % 12) + 1
            if d9_house in (1, 4, 5, 7, 9, 10):
                supported.add(body)
    return supported


def run(packet: Dict[str, Any]) -> Dict[str, Any]:
    positions = packet.get("D1") or packet.get("d1") or packet.get("positions") or {}
    longitudes: Dict[str, float] = {}
    speeds: Dict[str, float] = {}

    for body, info in positions.items():
        if isinstance(info, dict) and info.get("longitude") is not None:
            longitudes[body] = float(info["longitude"])
            if info.get("speed") is not None:
                speeds[body] = float(info["speed"])

    if "Asc" not in longitudes and "Lagna" in longitudes:
        longitudes["Asc"] = longitudes["Lagna"]

    raw_d1 = _vt_yogas.evaluate(longitudes, varga=1, speeds=speeds or None)
    d9_longitudes = _build_d9_synthetic_longitudes(packet, longitudes)
    raw_d9 = _vt_yogas.evaluate(d9_longitudes, varga=1, speeds=speeds or None)

    d9_active_names: Set[str] = {
        str(r.get("name", ""))
        for r in (raw_d9.get("rules") or [])
        if r.get("status") == "conditions_met"
    }
    d1_raaja = raw_d1.get("raaja_pairs") or []
    d9_raaja_set = {tuple(sorted(pair)) for pair in (raw_d9.get("raaja_pairs") or [])}
    confirmed_raaja_pairs = [
        pair for pair in d1_raaja if tuple(sorted(pair)) in d9_raaja_set
    ]
    d9_strong_bodies = _d9_supported_bodies(packet)

    all_d1_yogas: List[Dict[str, Any]] = []
    fructifying_yogas: List[Dict[str, Any]] = []

    for rule in raw_d1.get("rules") or []:
        if rule.get("status") == "conditions_met":
            raw_name = str(rule.get("name", ""))
            cat = str(rule.get("category", ""))
            cond = rule.get("conditions") or {}
            parts = _extract_participants(cond, d1_raaja, raw_name)

            exact_d9 = raw_name in d9_active_names
            if not exact_d9 and "raaja" in raw_name.lower() and confirmed_raaja_pairs:
                exact_d9 = True
            planet_d9_support = bool(parts) and any(p in d9_strong_bodies for p in parts)

            if exact_d9:
                d9_status = "D1 + D9 Exact Match"
                fructifies = True
            elif planet_d9_support:
                d9_status = "D9 Kendra/Trikona Supported"
                fructifies = True
            else:
                d9_status = "D1 Only (Weak in D9)"
                fructifies = False

            entry = {
                "raw_name": raw_name,
                "name": _format_yoga_title(raw_name),
                "category": cat.replace("_", " ").title(),
                "pdf_page": rule.get("pdf_page"),
                "participants": parts,
                "meaning": _describe_yoga(raw_name, cat),
                "d9_confirmed": exact_d9,
                "fructifies": fructifies,
                "d9_status": d9_status,
            }
            all_d1_yogas.append(entry)
            if fructifies:
                fructifying_yogas.append(entry)

    fructifying_yogas.sort(key=lambda x: (not x["d9_confirmed"], x["name"]))

    nature = raw_d1.get("nature") or {}
    return {
        "status": "ok",
        "rules_checked": int(raw_d1.get("rules_checked", 170)),
        "d1_active_count": len(all_d1_yogas),
        "active_count": len(fructifying_yogas),
        "active_yogas": fructifying_yogas,
        "all_d1_yogas": all_d1_yogas,
        "raaja_pairs": d1_raaja,
        "confirmed_raaja_pairs": confirmed_raaja_pairs,
        "benefics": nature.get("benefics") or [],
        "malefics": nature.get("malefics") or [],
    }
