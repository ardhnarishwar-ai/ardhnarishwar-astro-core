#!/usr/bin/env python3
"""
plugins/rahu_ketu_root.py
Complete Brihat Parashara Hora Shastra (BPHS Vol. 1 & 2, Dr. Suresh Chandra Mishra Ed.)
Rahu & Ketu (Chaya Graha) Magnetic Root Mechanism, 25-Rule Engine (NOD-01..NOD-25)
& Human-Prediction Astromedical Solution Translator.
"""

from __future__ import annotations

from typing import Any, Dict, List, Optional, Set, Tuple

SIGN_NAMES: Dict[int, str] = {
    1: "Aries", 2: "Taurus", 3: "Gemini", 4: "Cancer",
    5: "Leo", 6: "Virgo", 7: "Libra", 8: "Scorpio",
    9: "Sagittarius", 10: "Capricorn", 11: "Aquarius", 12: "Pisces",
}

SIGN_LORDS: Dict[int, str] = {
    1: "Mars", 2: "Venus", 3: "Mercury", 4: "Moon",
    5: "Sun", 6: "Mercury", 7: "Venus", 8: "Mars",
    9: "Jupiter", 10: "Saturn", 11: "Saturn", 12: "Jupiter",
}

OWN_SIGNS: Dict[str, Set[int]] = {
    "Sun": {5}, "Moon": {4}, "Mars": {1, 8}, "Mercury": {3, 6},
    "Jupiter": {9, 12}, "Venus": {2, 7}, "Saturn": {10, 11},
    "Rahu": {11}, "Ketu": {8},
}

EXALTATION_SIGNS: Dict[str, int] = {
    "Sun": 1, "Moon": 2, "Mars": 10, "Mercury": 6,
    "Jupiter": 4, "Venus": 12, "Saturn": 7, "Rahu": 2, "Ketu": 8,
}

MOOLATRIKONA_NODES: Dict[str, int] = {"Rahu": 3, "Ketu": 9}

DEBILITATION_SIGNS: Dict[str, int] = {
    "Sun": 7, "Moon": 8, "Mars": 4, "Mercury": 12,
    "Jupiter": 10, "Venus": 6, "Saturn": 1, "Rahu": 8, "Ketu": 2,
}

NATURAL_FRIENDS: Dict[str, Set[str]] = {
    "Sun": {"Moon", "Mars", "Jupiter"},
    "Moon": {"Sun", "Mercury"},
    "Mars": {"Sun", "Moon", "Jupiter"},
    "Mercury": {"Sun", "Venus"},
    "Jupiter": {"Sun", "Moon", "Mars"},
    "Venus": {"Mercury", "Saturn"},
    "Saturn": {"Mercury", "Venus"},
    "Rahu": {"Venus", "Saturn", "Mercury"},
    "Ketu": {"Venus", "Saturn", "Mercury"},
}

NATURAL_ENEMIES: Dict[str, Set[str]] = {
    "Sun": {"Venus", "Saturn"},
    "Moon": set(),
    "Mars": {"Mercury"},
    "Mercury": {"Moon"},
    "Jupiter": {"Mercury", "Venus"},
    "Venus": {"Sun", "Moon"},
    "Saturn": {"Sun", "Moon", "Mars"},
    "Rahu": {"Sun", "Moon", "Mars"},
    "Ketu": {"Sun", "Moon", "Mars"},
}

SEVEN_PLANETS = ("Sun", "Moon", "Mars", "Mercury", "Jupiter", "Venus", "Saturn")
NINE_PLANETS = ("Sun", "Moon", "Mars", "Mercury", "Jupiter", "Venus", "Saturn", "Rahu", "Ketu")

# BPHS Vol. 2 Ch. 52 Shloka 42 (Chara Dasha Swakshetra start domains)
RAHU_CHARA_SWAKSHETRA = {11, 12, 1, 2}   # Aquarius, Pisces, Aries, Taurus
KETU_CHARA_SWAKSHETRA = {8, 9, 10, 11}   # Scorpio, Sagittarius, Capricorn, Aquarius

# BPHS Vol. 2 Ch. 57.1 & Ch. 59.67 favorable Rahu Bhukti signs (Gajanta Aishwarya)
RAHU_CH57_ROYAL_SIGNS = {4, 6, 8, 9}             # Cancer, Virgo, Scorpio, Sagittarius
RAHU_CH59_FAVORABLE_SIGNS = {1, 2, 4, 5, 6, 9, 12}  # Aries, Taurus, Cancer, Leo, Virgo, Sag, Pisces
RAHU_CH59_FAVORABLE_HOUSES = {1, 2, 4, 5, 6, 9, 12}

# Planetary Organ-System Map for Raja's Magnetic Root Mechanism
PLANET_ORGAN_MAP: Dict[str, Dict[str, str]] = {
    "Sun": {
        "organ": "Heart, Vitality, Spine & Right Eye (Agni/Pitta)",
        "rahu_hyper": "Over-stimulation of ego/authority drive, arterial tension, heat spikes, or paternal friction.",
        "ketu_hypo": "Quiet withdrawal from status, depleted vitality if ungrounded, or deep solar-spiritual detachment.",
    },
    "Moon": {
        "organ": "Mind (Manas), Fluids, Lymph, Chest & Circadian Sleep",
        "rahu_hyper": "Heightened psychic/emotional overdrive, overthinking (Manoruga, Ch. 55.17), irregular sleep/diet.",
        "ketu_hypo": "Emotional detachment, inward silence, fluid/hydration irregularity, or subtle melancholy.",
    },
    "Mars": {
        "organ": "Blood, Bone Marrow, Muscles, Adrenals & Metabolic Heat",
        "rahu_hyper": "Impulsive intensity, inflammatory flare-ups, high adrenaline/blood pressure, or aggressive friction.",
        "ketu_hypo": "Surgical precision, sudden energy drops, hidden Pitta/inflammation, or silent endurance.",
    },
    "Mercury": {
        "organ": "Central Nervous System, Skin, Speech & Gut-Brain Axis",
        "rahu_hyper": "Hyper-analytical mental speed, unconventional genius, nervous restlessness, or over-talking.",
        "ketu_hypo": "Intuitive/non-linear insight, selective silence, nervous exhaustion, or gut-absorption sensitivity.",
    },
    "Jupiter": {
        "organ": "Liver, Lipid Metabolism, Endocrine Balance & Wisdom (Dhi)",
        "rahu_hyper": "Massive expansion/patronage (Maharaja Prasada if strong) or metabolic/liver overload if afflicted.",
        "ketu_hypo": "Deep scriptural/occult wisdom, ascetic detachment, or subtle endocrine/liver sluggishness if weak.",
    },
    "Venus": {
        "organ": "Reproductive System, Kidneys, Urinary Tract & Hormonal Glow",
        "rahu_hyper": "Intense sensory/material craving, unconventional romance, or urinary/sugar strain (Prameha, Ch. 57.57).",
        "ketu_hypo": "Refined minimalism, detachment from excess luxury, or hormonal/renal dryness if neglected.",
    },
    "Saturn": {
        "organ": "Bones, Joints, Teeth, Colon, Vata & Chronic Endurance",
        "rahu_hyper": "Heavy relentless ambition, chronic Vata/digestive pressure (Gulma, Ch. 57.28), boundary-breaking rigor.",
        "ketu_hypo": "Karmic discipline, ascetic minimalism, joint stiffness, or sudden detachment from tedious routines.",
    },
}

# All 12 D1 Nodal Axis Profiles (keyed by Rahu's house 1..12; Ketu is automatically in opposite house)
NODAL_AXIS_PROFILES: Dict[int, Dict[str, str]] = {
    1: {
        "axis": "1st / 7th Axis (Self-Identity vs. Partnership)",
        "rahu_pole": "Rahu in 1H: Intense drive for self-reinvention, unconventional persona, magnetic presence, head/nervous sensitivity.",
        "ketu_pole": "Ketu in 7H: Past-life mastery in partnerships; detachment, high standards, or karmic distance in marriage/alliances.",
        "solution": "Anchor self-reinvention in daily discipline while granting partners autonomy instead of expecting perfection.",
    },
    7: {
        "axis": "1st / 7th Axis (Self-Identity vs. Partnership)",
        "rahu_pole": "Rahu in 7H: Strong pull toward public dealings, marriage, foreign partners, or unconventional business alliances.",
        "ketu_pole": "Ketu in 1H: Introspective, self-effacing, spiritually tuned identity; avoid neglecting physical self-care.",
        "solution": "Build clear personal boundaries first so external partnerships/clients amplify rather than drain your core.",
    },
    2: {
        "axis": "2nd / 8th Axis (Accumulated Resources vs. Sudden Transformation)",
        "rahu_pole": "Rahu in 2H: Unconventional wealth creation, bold/foreign speech, irregular eating habits (watch wealth fluctuation, Ch. 56.12).",
        "ketu_pole": "Ketu in 8H: Sharp occult/diagnostic intuition, sudden insights, detachment from chronic fears or inheritance.",
        "solution": "Stabilize meal timings (fix akale bhojanam) and structured savings to channel Rahu's earning hunger cleanly.",
    },
    8: {
        "axis": "2nd / 8th Axis (Accumulated Resources vs. Sudden Transformation)",
        "rahu_pole": "Rahu in 8H: Deep attraction to hidden research, windfalls, crisis mastery; watch mysterious/chronic physical triggers (Ch. 57.5).",
        "ketu_pole": "Ketu in 2H: Minimal/blunt speech, detachment from family accumulation or traditional food/wealth routines.",
        "solution": "Channel 8H research intensity into structured diagnostics/astrology while maintaining steady family cashflow anchors.",
    },
    3: {
        "axis": "3rd / 9th Axis (Personal Effort/Courage vs. Higher Dharma)",
        "rahu_pole": "Rahu in 3H (Upachaya): High courage, media/digital communication mastery, self-made breakthroughs (Ch. 57.3).",
        "ketu_pole": "Ketu in 9H: Unconventional philosophy, pilgrimage instinct, or ideological independence from traditional authority.",
        "solution": "Use digital reach/communication boldly while keeping your classical ethical compass anchored.",
    },
    9: {
        "axis": "3rd / 9th Axis (Personal Effort/Courage vs. Higher Dharma)",
        "rahu_pole": "Rahu in 9H: Intense hunger for higher wisdom, foreign travel, heterodox teachers, or global dharmic reach.",
        "ketu_pole": "Ketu in 3H: Quiet, surgical courage, detachment from sibling drama, concise impactful effort.",
        "solution": "Pair big-picture dharmic vision with consistent small daily outreach actions.",
    },
    4: {
        "axis": "4th / 10th Axis (Inner Foundation/Home vs. Public Karma)",
        "rahu_pole": "Rahu in 4H: Restlessness in domestic environment, strong pull toward relocation/foreign residence, big assets/vehicles.",
        "ketu_pole": "Ketu in 10H: Detachment from hollow corporate titles, sudden career pivots, spiritualized/advisory vocation.",
        "solution": "Stop trying to fix chaotic domestic surroundings; protect your private workspace and build your autonomous career exit.",
    },
    10: {
        "axis": "4th / 10th Axis (Inner Foundation/Home vs. Public Karma)",
        "rahu_pole": "Rahu in 10H (Upachaya): Massive worldly ambition, unconventional public authority, rapid institutional/brand rise.",
        "ketu_pole": "Ketu in 4H: Emotional detachment from homeland or domestic comfort; inner ascetic calm.",
        "solution": "Schedule intentional rest and domestic grounding so relentless career drive does not burn out inner peace.",
    },
    5: {
        "axis": "5th / 11th Axis (Creative Intelligence vs. Collective Networks)",
        "rahu_pole": "Rahu in 5H: Unconventional creative intellect, speculative drive, intensity around progeny/mentoring.",
        "ketu_pole": "Ketu in 11H: Selective/spiritual gains, detachment from shallow social crowds.",
        "solution": "Avoid high-leverage impulsive speculation; pour creative intensity into systematic intellectual IP.",
    },
    11: {
        "axis": "5th / 11th Axis (Creative Intelligence vs. Collective Networks)",
        "rahu_pole": "Rahu in 11H (Upachaya): Expansive networks, foreign/digital gains, fulfillment of ambitious material goals.",
        "ketu_pole": "Ketu in 5H: Deep mantra-siddhi, intuitive/analytical brilliance, karmic detachment from ego-validation.",
        "solution": "Leverage your deep intuitive mastery (5H Ketu) to serve large digital communities (11H Rahu).",
    },
    6: {
        "axis": "6th / 12th Axis (Service/Conflict Mastery vs. Isolation/Moksha)",
        "rahu_pole": "Rahu in 6H (Classical Power Upachaya): Crushes rivals, debts, and chronic obstacles; strong healing/service drive.",
        "ketu_pole": "Ketu in 12H: Natural gateway to Moksha, ashram retreat, meditation, and subconscious liberation.",
        "solution": "Balance competitive daily execution with dedicated daily silence/sleep hygiene so nervous tension releases cleanly.",
    },
    12: {
        "axis": "6th / 12th Axis (Service/Conflict Mastery vs. Isolation/Moksha)",
        "rahu_pole": "Rahu in 12H: Foreign settlement, vivid subconscious dreams, nocturnal/sleep irregularities, or high outflow (Ch. 57.5).",
        "ketu_pole": "Ketu in 6H: Silent victory over adversaries, sharp diagnostic insight into subtle/root illnesses.",
        "solution": "Guard circadian sleep boundaries strictly and channel foreign/remote reach into structured healing service.",
    },
}


def _house_from(target_sign: int, base_sign: int) -> int:
    return ((target_sign - base_sign) % 12) + 1


def _sign_offset(base_sign: int, steps_1_based: int) -> int:
    return ((base_sign - 1 + (steps_1_based - 1)) % 12) + 1


def _is_dignified(planet: str, sign: int) -> bool:
    return (
        sign in OWN_SIGNS.get(planet, set())
        or EXALTATION_SIGNS.get(planet) == sign
        or MOOLATRIKONA_NODES.get(planet) == sign
    )


def _is_debilitated(planet: str, sign: int) -> bool:
    return DEBILITATION_SIGNS.get(planet) == sign


def _dignity_label(planet: str, sign: int) -> str:
    if EXALTATION_SIGNS.get(planet) == sign:
        return "Exalted"
    if MOOLATRIKONA_NODES.get(planet) == sign:
        return "Moolatrikona"
    if sign in OWN_SIGNS.get(planet, set()):
        return "Own Sign"
    if DEBILITATION_SIGNS.get(planet) == sign:
        return "Debilitated"
    disp = SIGN_LORDS.get(sign, "")
    if disp in NATURAL_FRIENDS.get(planet, set()):
        return "Friendly"
    if disp in NATURAL_ENEMIES.get(planet, set()):
        return "Enemy"
    return "Neutral"


def _graha_aspected_signs(planet: str, from_sign: int) -> Set[int]:
    if not from_sign:
        return set()
    offsets = [7]
    if planet == "Mars":
        offsets = [4, 7, 8]
    elif planet == "Jupiter":
        offsets = [5, 7, 9]
    elif planet == "Saturn":
        offsets = [3, 7, 10]
    elif planet in ("Rahu", "Ketu"):
        offsets = [5, 7, 9]
    return {_sign_offset(from_sign, o) for o in offsets}


def _compute_d12_sign(sign_num: int, deg_in_sign: float) -> int:
    part = min(11, max(0, int(deg_in_sign // 2.5)))
    return ((sign_num - 1 + part) % 12) + 1


def _extract_natural_benefics_malefics(d1: Dict[str, Dict[str, Any]]) -> Tuple[Set[str], Set[str]]:
    sun_lon = float((d1.get("Sun") or {}).get("longitude", 0.0))
    moon_lon = float((d1.get("Moon") or {}).get("longitude", 0.0))
    elong = (moon_lon - sun_lon) % 360.0
    waxing_moon = 0.0 < elong < 180.0

    malefics: Set[str] = {"Sun", "Mars", "Saturn", "Rahu", "Ketu"}
    benefics: Set[str] = {"Jupiter", "Venus"}
    if waxing_moon:
        benefics.add("Moon")
    else:
        malefics.add("Moon")

    mer_sign = int((d1.get("Mercury") or {}).get("sign_num", 0))
    mer_co_mal = any(
        int((d1.get(m) or {}).get("sign_num", 0)) == mer_sign
        for m in ("Sun", "Mars", "Saturn", "Rahu", "Ketu")
        if mer_sign
    )
    mer_co_ben = any(
        int((d1.get(b) or {}).get("sign_num", 0)) == mer_sign
        for b in ("Jupiter", "Venus")
        if mer_sign
    )
    if mer_co_mal and not mer_co_ben:
        malefics.add("Mercury")
    else:
        benefics.add("Mercury")

    return benefics, malefics


def _extract_active_dasha(packet: Dict[str, Any]) -> Dict[str, str]:
    dasha = packet.get("dasha") or {}
    md_lord = ""
    ad_lord = ""
    if isinstance(dasha, dict):
        cur = dasha.get("current") or dasha.get("active") or dasha.get("current_dasha") or {}
        if isinstance(cur, dict):
            md_lord = str(cur.get("mahadasha") or cur.get("md") or cur.get("lord") or "")
            ad_lord = str(cur.get("antardasha") or cur.get("ad") or cur.get("bhukti") or "")
        if not md_lord and isinstance(dasha.get("mahadasha"), str):
            md_lord = dasha["mahadasha"]
        if not ad_lord and isinstance(dasha.get("antardasha"), str):
            ad_lord = dasha["antardasha"]
        vim = dasha.get("vimshottari")
        if isinstance(vim, dict):
            vcur = vim.get("current") or vim.get("active") or {}
            if isinstance(vcur, dict):
                md_lord = md_lord or str(vcur.get("mahadasha") or vcur.get("md") or vcur.get("lord") or "")
                ad_lord = ad_lord or str(vcur.get("antardasha") or vcur.get("ad") or vcur.get("bhukti") or "")
    return {
        "mahadasha": md_lord.strip().title() if md_lord else "",
        "antardasha": ad_lord.strip().title() if ad_lord else "",
    }


def _extract_transit_positions(packet: Dict[str, Any]) -> Dict[str, Dict[str, Any]]:
    plugins = packet.get("plugins") or {}
    gochara = plugins.get("gochara") or plugins.get("transits") or (packet.get("extra") or {}).get("transits") or {}
    out: Dict[str, Dict[str, Any]] = {}
    if isinstance(gochara, dict):
        src = gochara.get("positions") or gochara.get("planets") or gochara.get("transit_positions") or gochara
        if isinstance(src, dict):
            for p in NINE_PLANETS:
                info = src.get(p) or src.get(p.lower())
                if isinstance(info, dict):
                    s_num = int(info.get("sign_num") or info.get("rashi_num") or 0)
                    lon = info.get("longitude")
                    if not s_num and lon is not None:
                        s_num = int(float(lon) // 30.0) + 1
                    deg = float(info.get("degree_in_sign") or (float(lon) % 30.0 if lon is not None else 15.0))
                    if 1 <= s_num <= 12:
                        out[p] = {"sign_num": s_num, "degree_in_sign": deg, "longitude": lon}
                elif isinstance(info, int) and 1 <= info <= 12:
                    out[p] = {"sign_num": info, "degree_in_sign": 15.0, "longitude": (info - 1) * 30.0 + 15.0}
    return out


def run(packet: Dict[str, Any]) -> Dict[str, Any]:
    d1: Dict[str, Dict[str, Any]] = packet.get("D1") or {}
    if not d1 or "Lagna" not in d1 or "Rahu" not in d1 or "Ketu" not in d1:
        return {"status": "standby", "reason": "Missing D1 Lagna/Rahu/Ketu planetary positions in chart packet."}

    vargas = packet.get("vargas") or {}
    d9: Dict[str, int] = vargas.get("D9") or packet.get("D9") or {}
    d12_raw: Dict[str, int] = vargas.get("D12") or packet.get("D12") or {}

    lagna_info = d1.get("Lagna") or {}
    lagna_sign = int(lagna_info.get("sign_num") or 0)
    if not (1 <= lagna_sign <= 12):
        return {"status": "standby", "reason": "Invalid Lagna sign in D1."}
    lagna_deg = float(lagna_info.get("degree_in_sign") or (float(lagna_info.get("longitude", 0.0)) % 30.0))

    benefics, malefics = _extract_natural_benefics_malefics(d1)

    p_sign: Dict[str, int] = {}
    p_house: Dict[str, int] = {}
    p_deg: Dict[str, float] = {}
    for p in NINE_PLANETS:
        info = d1.get(p) or {}
        s = int(info.get("sign_num") or 0)
        if 1 <= s <= 12:
            p_sign[p] = s
            p_house[p] = _house_from(s, lagna_sign)
            p_deg[p] = float(info.get("degree_in_sign") or (float(info.get("longitude", 0.0)) % 30.0))

    rahu_sign = p_sign["Rahu"]
    ketu_sign = p_sign["Ketu"]
    rahu_house = p_house["Rahu"]
    ketu_house = p_house["Ketu"]
    rahu_disp = SIGN_LORDS[rahu_sign]
    ketu_disp = SIGN_LORDS[ketu_sign]

    house_signs = {h: _sign_offset(lagna_sign, h) for h in range(1, 13)}
    house_lords = {h: SIGN_LORDS[house_signs[h]] for h in range(1, 13)}
    kendra_lords = {house_lords[h] for h in (1, 4, 7, 10)}
    trikona_lords = {house_lords[h] for h in (1, 5, 9)}
    dusthana_lords = {house_lords[h] for h in (6, 8, 12)}
    maraka_lords = {house_lords[2], house_lords[7]}

    occupants_by_sign: Dict[int, List[str]] = {s: [] for s in range(1, 13)}
    aspects_by_sign: Dict[int, List[str]] = {s: [] for s in range(1, 13)}
    for p, s in p_sign.items():
        occupants_by_sign[s].append(p)
        for asp_s in _graha_aspected_signs(p, s):
            aspects_by_sign[asp_s].append(p)

    # =========================================================================
    # MODULE 1: CORE NATURE, LORDSHIP/DIGNITY & MAGNETIC ROOT MECHANICS
    # =========================================================================
    rahu_conj = [p for p in occupants_by_sign[rahu_sign] if p != "Rahu"]
    ketu_conj = [p for p in occupants_by_sign[ketu_sign] if p != "Ketu"]
    rahu_asp_by = [p for p in aspects_by_sign[rahu_sign] if p not in ("Rahu", "Ketu")]
    ketu_asp_by = [p for p in aspects_by_sign[ketu_sign] if p not in ("Rahu", "Ketu")]

    rahu_touches = sorted(set(rahu_conj + rahu_asp_by))
    ketu_touches = sorted(set(ketu_conj + ketu_asp_by))

    rahu_aspects_signs = _graha_aspected_signs("Rahu", rahu_sign)
    ketu_aspects_signs = _graha_aspected_signs("Ketu", ketu_sign)
    planets_magnetized_by_rahu = sorted(
        set(rahu_conj + [p for s in rahu_aspects_signs for p in occupants_by_sign[s] if p in SEVEN_PLANETS])
    )
    planets_magnetized_by_ketu = sorted(
        set(ketu_conj + [p for s in ketu_aspects_signs for p in occupants_by_sign[s] if p in SEVEN_PLANETS])
    )

    rahu_disp_house = p_house.get(rahu_disp, 0)
    ketu_disp_house = p_house.get(ketu_disp, 0)
    rahu_disp_strong = bool(
        rahu_disp_house in (1, 4, 5, 7, 9, 10, 11)
        and not _is_debilitated(rahu_disp, p_sign.get(rahu_disp, 0))
    )
    ketu_disp_strong = bool(
        ketu_disp_house in (1, 4, 5, 7, 9, 10, 11)
        and not _is_debilitated(ketu_disp, p_sign.get(ketu_disp, 0))
    )

    # Golden Rule (Vol. 1 Ch. 34, Shloka 11-13): Kendra-Trikona Raja Yoga Karaka
    rahu_in_kendra_trikona_link = (rahu_house in (1, 4, 7, 10)) and any(p in trikona_lords for p in rahu_touches)
    ketu_in_kendra_trikona_link = (ketu_house in (1, 4, 7, 10)) and any(p in trikona_lords for p in ketu_touches)
    nodal_kendra_raja_yoga = bool(rahu_in_kendra_trikona_link or ketu_in_kendra_trikona_link)

    rahu_in_trikona_kendra_link = (rahu_house in (1, 5, 9)) and any(p in kendra_lords for p in rahu_touches)
    ketu_in_trikona_kendra_link = (ketu_house in (1, 5, 9)) and any(p in kendra_lords for p in ketu_touches)
    nodal_trikona_raja_yoga = bool(rahu_in_trikona_kendra_link or ketu_in_trikona_kendra_link)

    module_1_core = {
        "rahu": {
            "sign": SIGN_NAMES[rahu_sign],
            "house": rahu_house,
            "dignity": _dignity_label("Rahu", rahu_sign),
            "dispositor": rahu_disp,
            "dispositor_house": rahu_disp_house,
            "dispositor_strong": rahu_disp_strong,
            "conjoined_planets": rahu_conj,
            "aspected_by": rahu_asp_by,
            "mechanism": "Sanivad Rahu (Vata-Tamas): amplifies, expands, creates worldly hunger & unconventional breakthroughs.",
            "in_ch57_royal_sign": rahu_sign in RAHU_CH57_ROYAL_SIGNS,
            "in_ch59_favorable_sign": rahu_sign in RAHU_CH59_FAVORABLE_SIGNS,
        },
        "ketu": {
            "sign": SIGN_NAMES[ketu_sign],
            "house": ketu_house,
            "dignity": _dignity_label("Ketu", ketu_sign),
            "dispositor": ketu_disp,
            "dispositor_house": ketu_disp_house,
            "dispositor_strong": ketu_disp_strong,
            "conjoined_planets": ketu_conj,
            "aspected_by": ketu_asp_by,
            "mechanism": "Kujavad Ketu (Pitta-Vata): severs excess, sharpens intuition, triggers spiritual/karmic filtering.",
        },
        "magnetic_root_triggers": {
            "rahu_hyper_magnetized_planets": planets_magnetized_by_rahu,
            "ketu_hypo_magnetized_planets": planets_magnetized_by_ketu,
            "raja_yoga_kendra_trikona_active": nodal_kendra_raja_yoga,
            "raja_yoga_trikona_kendra_active": nodal_trikona_raja_yoga,
        },
    }

    # =========================================================================
    # MODULE 2: 12-HOUSE AXIS PAIRING & PLANETARY ORGAN REACTION MAP
    # =========================================================================
    axis_profile = NODAL_AXIS_PROFILES.get(rahu_house, NODAL_AXIS_PROFILES[1])

    grahana_contacts: List[str] = []
    if "Sun" in rahu_conj:
        grahana_contacts.append("Sun + Rahu (Solar Eclipse Contact: authority/father friction or sovereign drive)")
    if "Sun" in ketu_conj:
        grahana_contacts.append("Sun + Ketu (Solar Detachment Contact: quiet authority or vitality pacing)")
    if "Moon" in rahu_conj:
        grahana_contacts.append("Moon + Rahu (Lunar Eclipse Contact: psychic overdrive & Manoruga anxiety, Ch. 55.17)")
    if "Moon" in ketu_conj:
        grahana_contacts.append("Moon + Ketu (Lunar Detachment Contact: emotional withdrawal & deep intuition)")

    organ_reactions: List[Dict[str, str]] = []
    for p in SEVEN_PLANETS:
        in_r_conj = p in rahu_conj
        in_k_conj = p in ketu_conj
        in_r_mag = p in planets_magnetized_by_rahu
        in_k_mag = p in planets_magnetized_by_ketu
        if in_r_conj or in_k_conj or in_r_mag or in_k_mag:
            omap = PLANET_ORGAN_MAP[p]
            if in_r_conj or (in_r_mag and not in_k_conj):
                pole = "Rahu Hyper-Trigger (Conjunction)" if in_r_conj else "Rahu Hyper-Trigger (Aspect)"
                reaction = omap["rahu_hyper"]
            else:
                pole = "Ketu Hypo-Trigger (Conjunction)" if in_k_conj else "Ketu Hypo-Trigger (Aspect)"
                reaction = omap["ketu_hypo"]
            organ_reactions.append(
                {
                    "planet": p,
                    "organ_system": omap["organ"],
                    "magnetic_pole": pole,
                    "clinical_behavioral_reaction": reaction,
                }
            )

    module_2_axis = {
        "nodal_axis_name": axis_profile["axis"],
        "rahu_house": rahu_house,
        "ketu_house": ketu_house,
        "rahu_pole_expression": axis_profile["rahu_pole"],
        "ketu_pole_expression": axis_profile["ketu_pole"],
        "axis_balance_solution": axis_profile["solution"],
        "grahana_luminary_contacts": grahana_contacts,
        "kendra_trikona_lords_linked": sorted({p for p in (rahu_touches + ketu_touches) if p in (kendra_lords | trikona_lords)}),
        "dusthana_maraka_lords_linked": sorted({p for p in (rahu_touches + ketu_touches) if p in (dusthana_lords | maraka_lords)}),
        "magnetic_organ_reaction_map": organ_reactions,
    }

    # =========================================================================
    # MODULE 3: DIVISIONAL CHARTS SYNTHESIS (D9 NAVAMSA & D12 DWADASAMSA)
    # =========================================================================
    rahu_d9_sign = int(d9.get("Rahu") or 0)
    ketu_d9_sign = int(d9.get("Ketu") or 0)
    rahu_d9_dignity = _dignity_label("Rahu", rahu_d9_sign) if rahu_d9_sign else "Unknown"
    ketu_d9_dignity = _dignity_label("Ketu", ketu_d9_sign) if ketu_d9_sign else "Unknown"

    # Shubha (benefic sign: 2,3,4,6,7,9,12), Mitra (Friendly), or Tunga (Exalted/Own) Navamsa
    benefic_signs = {2, 3, 4, 6, 7, 9, 12}
    rahu_d9_auspicious = bool(
        rahu_d9_sign and (rahu_d9_sign in benefic_signs or rahu_d9_dignity in ("Exalted", "Moolatrikona", "Own Sign", "Friendly"))
    )
    ketu_d9_auspicious = bool(
        ketu_d9_sign and (ketu_d9_sign in benefic_signs or ketu_d9_dignity in ("Exalted", "Moolatrikona", "Own Sign", "Friendly"))
    )
    vargottama_nodes = bool(rahu_d9_sign == rahu_sign and ketu_d9_sign == ketu_sign)

    # D12 Dwadasamsa calculation & Rinanubandha audit
    d12: Dict[str, int] = {}
    if isinstance(d12_raw, dict) and d12_raw:
        for k, v in d12_raw.items():
            if isinstance(v, int) and 1 <= v <= 12:
                d12[k] = v
    if "Lagna" not in d12:
        d12["Lagna"] = _compute_d12_sign(lagna_sign, lagna_deg)
    for p in NINE_PLANETS:
        if p not in d12 and p in p_sign:
            d12[p] = _compute_d12_sign(p_sign[p], p_deg.get(p, 0.0))

    d12_lagna = d12.get("Lagna", 0)
    d12_sun = d12.get("Sun", 0)
    d12_moon = d12.get("Moon", 0)
    d12_rahu = d12.get("Rahu", 0)
    d12_ketu = d12.get("Ketu", 0)
    d12_jup = d12.get("Jupiter", 0)
    d12_jup_shields = ({d12_jup} | _graha_aspected_signs("Jupiter", d12_jup)) if d12_jup else set()

    d12_afflicted_points: List[str] = []
    for label, s_val in (("D12 Lagna", d12_lagna), ("D12 Sun", d12_sun), ("D12 Moon", d12_moon)):
        if s_val and s_val in (d12_rahu, d12_ketu) and s_val not in d12_jup_shields:
            d12_afflicted_points.append(label)
    d12_rinanubandha_active = bool(d12_afflicted_points)

    module_3_vargas = {
        "d9_rahu_sign": SIGN_NAMES.get(rahu_d9_sign, ""),
        "d9_rahu_dignity": rahu_d9_dignity,
        "d9_ketu_sign": SIGN_NAMES.get(ketu_d9_sign, ""),
        "d9_ketu_dignity": ketu_d9_dignity,
        "d9_shubha_mitra_tunga_active": bool(rahu_d9_auspicious or ketu_d9_auspicious),
        "vargottama_nodal_axis": vargottama_nodes,
        "d12_rahu_sign": SIGN_NAMES.get(d12_rahu, ""),
        "d12_ketu_sign": SIGN_NAMES.get(d12_ketu, ""),
        "d12_rinanubandha_active": d12_rinanubandha_active,
        "d12_afflicted_points": d12_afflicted_points,
        "d12_lineage_note": (
            f"Unresolved ancestral/lineage pattern flagged on {', '.join(d12_afflicted_points)} (Ch. 86); resolve via ancestral gratitude & charity."
            if d12_rinanubandha_active
            else "D12 nodal axis is balanced or shielded by Jupiter; supportive ancestral merit."
        ),
    }

    # =========================================================================
    # MODULE 4: TIMING & ACTIVATION (VIMSHOTTARI, CHARA & GOCHARA 18-MO SHIFTS)
    # =========================================================================
    dasha_cur = _extract_active_dasha(packet)
    md = dasha_cur["mahadasha"]
    ad = dasha_cur["antardasha"]

    jup_sign = p_sign.get("Jupiter", 0)
    jup_house = p_house.get("Jupiter", 0)
    jup_strong = bool(
        jup_sign
        and (jup_house in (1, 4, 5, 7, 9, 10) or _is_dignified("Jupiter", jup_sign))
        and not _is_debilitated("Jupiter", jup_sign)
        and not bool((d1.get("Jupiter") or {}).get("combust", False))
    )
    sat_sign = p_sign.get("Saturn", 0)
    ven_sign = p_sign.get("Venus", 0)
    sat_from_rahu = _house_from(sat_sign, rahu_sign) if sat_sign else 0
    ven_from_rahu = _house_from(ven_sign, rahu_sign) if ven_sign else 0

    rahu_md_rahu_ad_royal = (md == "Rahu" and ad == "Rahu" and rahu_sign in RAHU_CH57_ROYAL_SIGNS)
    rahu_md_jup_ad_waxing = (md == "Rahu" and ad == "Jupiter" and jup_strong)
    rahu_md_sat_ad_strain = (md == "Rahu" and ad == "Saturn" and sat_from_rahu in (6, 8, 12))
    ketu_has_benefic_or_1l = any(p in benefics or p == house_lords[1] for p in ketu_touches)
    rahu_md_ketu_ad_chhidra = (md == "Rahu" and ad == "Ketu" and not ketu_has_benefic_or_1l)

    ven_with_malefics = any(p in malefics for p in occupants_by_sign.get(ven_sign, []) if p != "Venus")
    rahu_md_ven_ad_prameha = (md == "Rahu" and ad == "Venus" and (ven_from_rahu in (6, 8, 12) or ven_with_malefics))
    sun_md_rahu_ad_2mo = (md == "Sun" and ad == "Rahu" and rahu_house in (1, 4, 5, 7, 9, 10) and rahu_d9_auspicious)
    rahu_has_benefic_link = any(p in benefics for p in rahu_touches)
    jup_md_rahu_ad_5mo = (md == "Jupiter" and ad == "Rahu" and rahu_house in (1, 4, 5, 7, 9, 10) and rahu_has_benefic_link)
    sat_md_rahu_ad_gajanta = (md == "Saturn" and ad == "Rahu" and (rahu_house in RAHU_CH59_FAVORABLE_HOUSES or rahu_sign in RAHU_CH59_FAVORABLE_SIGNS))

    ad_sign = p_sign.get(ad, 0) if ad else 0
    ad_from_ketu = _house_from(ad_sign, ketu_sign) if ad_sign else 0
    h8_lord = house_lords[8]
    ketu_md_depletion = (
        md == "Ketu"
        and bool(ad)
        and (ad_from_ketu in (8, 12) or (ad_sign and ad_sign == p_sign.get(h8_lord, -1)))
    )

    # Chara Dasha Rules (Vol. 2 Ch. 52)
    rahu_chara_swakshetra_active = bool(rahu_sign in RAHU_CHARA_SWAKSHETRA or lagna_sign in RAHU_CHARA_SWAKSHETRA)
    ketu_chara_swakshetra_active = bool(ketu_sign in KETU_CHARA_SWAKSHETRA or lagna_sign in KETU_CHARA_SWAKSHETRA)
    # Rashi from which Rahu is in 10th house -> Punyatirthatanam (Shloka 64)
    chara_pilgrimage_rashi = _sign_offset(rahu_sign, 4)  # _house_from(rahu_sign, chara_pilgrimage_rashi) == 10
    # Dashante (Shloka 46-47): Rahu-occupied or Rahu-co-ruled (Aquarius 11) sign trined by malefics
    rahu_dashante_signs: List[int] = []
    for cand_s in sorted({rahu_sign, 11}):
        trines = {cand_s, _sign_offset(cand_s, 5), _sign_offset(cand_s, 9)}
        mal_in_trines = [
            p for ts in trines for p in occupants_by_sign[ts]
            if p in malefics and p != "Rahu"
        ]
        if mal_in_trines:
            rahu_dashante_signs.append(cand_s)

    # Gochara 18-Month Axis Shift Check (NOD-25)
    transits = _extract_transit_positions(packet)
    gochara_hits: List[str] = []
    if "Rahu" in transits or "Ketu" in transits:
        t_ra = (transits.get("Rahu") or {}).get("sign_num")
        t_ke = (transits.get("Ketu") or {}).get("sign_num")
        moon_sign = p_sign.get("Moon", 0)
        md_sign = p_sign.get(md, 0) if md else 0
        for node_lbl, ts in (("Transit Rahu", t_ra), ("Transit Ketu", t_ke)):
            if not ts:
                continue
            if ts in (lagna_sign, house_signs[7]):
                gochara_hits.append(f"{node_lbl} ({SIGN_NAMES[ts]}) crossing Natal 1/7 Lagna Axis")
            if moon_sign and ts == moon_sign:
                gochara_hits.append(f"{node_lbl} ({SIGN_NAMES[ts]}) crossing Natal Moon (Emotional/Mind Reset)")
            if md_sign and ts == md_sign:
                gochara_hits.append(f"{node_lbl} ({SIGN_NAMES[ts]}) activating Natal Mahadasha Lord {md}")
            if ts in (rahu_sign, ketu_sign):
                gochara_hits.append(f"{node_lbl} ({SIGN_NAMES[ts]}) Nodal Return / Half-Return Axis")

    gochara_axis_shift_active = bool(gochara_hits)

    module_4_timing = {
        "current_mahadasha": md or "Not supplied in packet",
        "current_antardasha": ad or "Not supplied in packet",
        "active_nodal_dasha_flags": {
            "rahu_rahu_royal_ch57": rahu_md_rahu_ad_royal,
            "rahu_jupiter_waxing_growth_ch57": rahu_md_jup_ad_waxing,
            "rahu_saturn_gulma_strain_ch57": rahu_md_sat_ad_strain,
            "rahu_ketu_chhidra_vata_jvara_ch57": rahu_md_ketu_ad_chhidra,
            "rahu_venus_prameha_caution_ch57": rahu_md_ven_ad_prameha,
            "sun_rahu_2mo_turbulence_rise_ch54": sun_md_rahu_ad_2mo,
            "jupiter_rahu_5mo_wealth_ch58": jup_md_rahu_ad_5mo,
            "saturn_rahu_gajanta_ch59": sat_md_rahu_ad_gajanta,
            "ketu_md_depletion_ch57_58": ketu_md_depletion,
        },
        "chara_dasha_nodal_windows": {
            "rahu_swakshetra_start_signs_ch52_42": [SIGN_NAMES[s] for s in sorted(RAHU_CHARA_SWAKSHETRA)],
            "ketu_swakshetra_start_signs_ch52_42": [SIGN_NAMES[s] for s in sorted(KETU_CHARA_SWAKSHETRA)],
            "punyatirthatanam_rashi_ch52_64": SIGN_NAMES[chara_pilgrimage_rashi],
            "dashante_caution_signs_ch52_46": [SIGN_NAMES[s] for s in rahu_dashante_signs],
        },
        "gochara_18mo_axis_shift": {
            "active": gochara_axis_shift_active,
            "hits": gochara_hits,
            "summary": "; ".join(gochara_hits) if gochara_hits else (
                "Live transit data not attached; pass Gochara positions to audit 18-month nodal triggers."
                if not transits
                else "No direct transit Rahu/Ketu hit on Natal 1/7, Moon, or MD Lord."
            ),
        },
    }

    # =========================================================================
    # MODULE 5: CLASSICAL NODAL YOGAS, AFFLICTIONS, MITIGATIONS & SHANTI
    # =========================================================================
    rahu_upachaya = rahu_house in (3, 6, 10, 11)
    rahu_upachaya_benefic = rahu_upachaya and rahu_has_benefic_link

    # Nuanced Guru-Chandala (Vol. 2 Ch. 57.8 & 58.71)
    rahu_jup_contact = bool(jup_sign and (jup_sign == rahu_sign or jup_sign in rahu_aspects_signs or rahu_sign in _graha_aspected_signs("Jupiter", jup_sign)))
    if rahu_jup_contact and jup_strong:
        guru_chandala_verdict = "Maharaja Prasada (Constructive Rahu-Jupiter Expansion & Unconventional Wisdom, Ch. 57.8/58.71)"
    elif rahu_jup_contact:
        guru_chandala_verdict = "Afflicted Guru-Chandala Caution (Weak/Dusthana Jupiter: guard ethical clarity & liver/metabolic pacing)"
    else:
        guru_chandala_verdict = "Absent"

    # Pravrajya / Ascetic Nodal Link (Vol. 2 Ch. 82)
    ketu_ascetic_link = any(
        p in ketu_conj for p in ("Moon", "Saturn", house_lords[9], house_lords[12])
    ) or ketu_house == 12

    # Maraka / Dusthana Nodal Affliction (Apamrityu Bhaya)
    nodal_maraka_link = bool(
        rahu_house in (2, 7)
        or ketu_house in (2, 7)
        or any(p in maraka_lords for p in (rahu_conj + ketu_conj))
    )

    mitigations: List[str] = []
    if rahu_upachaya:
        mitigations.append(f"Rahu in Upachaya ({rahu_house}H): converts restlessness into competitive mastery (Ch. 54.25, 57.3).")
    if rahu_disp_strong:
        mitigations.append(f"Strong Rahu Dispositor ({rahu_disp} in {rahu_disp_house}H) stabilizes external ambition.")
    if ketu_disp_strong:
        mitigations.append(f"Strong Ketu Dispositor ({ketu_disp} in {ketu_disp_house}H) grounds spiritual/intuitive detachment.")
    if jup_strong and (rahu_sign in _graha_aspected_signs("Jupiter", jup_sign) or ketu_sign in _graha_aspected_signs("Jupiter", jup_sign)):
        mitigations.append("Strong Jupiter aspects nodal axis: neutralizes destructive volatility (Ch. 53.14).")

    rahu_shanti = [
        "Durga Patha / Durga Japa (BPHS Vol. 2 Ch. 54.31)",
        "Mrityunjaya Japa & Rudra Abhishek / Aghora Mantra (Ch. 56.13, 57.7, 58.78)",
        "Naga Puja & charity of black sesame / dark cloth to break grasping loops",
    ]
    ketu_shanti = [
        "Mrityunjaya Japa & Durga Japa (BPHS Vol. 2 Ch. 54.64, 55.52, 58.38)",
        "Ganesha / Rudra worship for mental clarity and nervous stability",
        "Charity of multi-colored cloth or grains (Chhaga/Anna Dana)",
    ]

    module_5_yogas_shanti = {
        "rahu_upachaya_power": rahu_upachaya,
        "guru_chandala_nuanced_verdict": guru_chandala_verdict,
        "ketu_pravrajya_ascetic_link": ketu_ascetic_link,
        "nodal_maraka_apamrityu_caution": nodal_maraka_link,
        "structural_mitigations": mitigations,
        "bphs_shanti_remedies": {
            "rahu_remedies": rahu_shanti,
            "ketu_remedies": ketu_shanti,
        },
    }

    # =========================================================================
    # MODULE 6: ASTROMEDICAL & HUMAN-PREDICTION ROOT TRANSLATION PROTOCOL
    # =========================================================================
    internal_discipline_anchors = [
        "Circadian & Meal Anchor: Fix sleep and meal timings strictly to neutralize Rahu's akale bhojanam (irregular eating/nocturnal overdrive, Ch. 59.47).",
        "Prana & Vagal Grounding: 10-15 min rhythmic breathwork or Mrityunjaya/Durga Japa daily to calm Vata-Tamas nervous over-stimulation.",
        "Structured Solitude: Honor Ketu's daily quiet window for research/meditation so detachment becomes clarity instead of irritation.",
        "Conscious Release (Dana): Regular small acts of charity break Rahu's subconscious craving/hoarding loop.",
    ]
    external_noise_filter = (
        f"Separate your controllable daily self-discipline from external noise around your {axis_profile['axis']}. "
        f"External indiscipline, market swings, or chaotic surroundings are predictable weather cycles of {SIGN_NAMES[rahu_sign]} Rahu — "
        f"respond with quiet boundaries rather than reactive friction."
    )

    primary_organ_summary = (
        f"{organ_reactions[0]['planet']} ({organ_reactions[0]['organ_system']}) via {organ_reactions[0]['magnetic_pole']}"
        if organ_reactions
        else f"House-axis polarity ({axis_profile['axis']}) mediated by dispositors {rahu_disp} & {ketu_disp}"
    )

    human_narrative = (
        f"At the root level, your chart's magnetic polarity operates across the {axis_profile['axis']} "
        f"(Rahu in {rahu_house}H {SIGN_NAMES[rahu_sign]} pulling expansion/hunger; Ketu in {ketu_house}H {SIGN_NAMES[ketu_sign]} pulling detachment/mastery). "
        f"The primary organ-planet reaction triggered by this nodal magnet is {primary_organ_summary}. "
        f"{axis_profile['solution']} "
        f"Treat external friction as transient nodal weather, lock your daily circadian and mantra anchors, and let consistent execution turn raw magnetic drive into lasting mastery."
    )

    module_6_astromedical_human = {
        "root_magnetic_driver": primary_organ_summary,
        "rahu_hyper_signature": f"Rahu in {rahu_house}H ({SIGN_NAMES[rahu_sign]}): Hyper-function / over-stimulation / craving pole.",
        "ketu_hypo_signature": f"Ketu in {ketu_house}H ({SIGN_NAMES[ketu_sign]}): Hypo-function / detachment / surgical-insight pole.",
        "internal_discipline_anchors": internal_discipline_anchors,
        "external_noise_filter": external_noise_filter,
        "human_narrative": human_narrative,
    }

    # =========================================================================
    # MODULE 7: ALGORITHMIC RULE TABLE (NOD-01 TO NOD-25)
    # =========================================================================
    rules: List[Dict[str, Any]] = []

    def _add_rule(
        rule_id: str,
        triggered: bool,
        chart_factor: str,
        sutra: str,
        outcome: str,
        evidence: str,
        bphs_ref: str,
        status_override: Optional[str] = None,
    ) -> None:
        rules.append(
            {
                "rule_id": rule_id,
                "triggered": triggered,
                "status": status_override or ("TRIGGERED" if triggered else "NOT_TRIGGERED"),
                "chart_factor": chart_factor,
                "sutra": sutra,
                "outcome": outcome,
                "evidence": evidence,
                "bphs_ref": bphs_ref,
            }
        )

    _add_rule(
        "NOD-01",
        nodal_kendra_raja_yoga,
        "D1 (Kendra-Trikona Link)",
        "Rahu/Ketu in Kendra (1,4,7,10) + Conjoined/Aspected by Trikona Lord",
        "Exponential Raja Yoga; rapid status rise. Channel ambition into structured leadership.",
        f"Rahu={rahu_house}H touches {rahu_touches}; Ketu={ketu_house}H touches {ketu_touches}; TrikonaL={sorted(trikona_lords)}",
        "Vol. 1, Ch. 34, Shloka 11-13",
    )
    _add_rule(
        "NOD-02",
        nodal_trikona_raja_yoga,
        "D1 (Trikona-Kendra Link)",
        "Rahu/Ketu in Trikona (1,5,9) + Conjoined/Aspected by Kendra Lord",
        "Dharmic breakthroughs, foreign recognition, and creative/intellectual authority.",
        f"Rahu={rahu_house}H, Ketu={ketu_house}H; KendraL={sorted(kendra_lords)}",
        "Vol. 1, Ch. 34, Shloka 11-13",
    )
    _add_rule(
        "NOD-03",
        rahu_upachaya_benefic,
        "D1 (Upachaya Bhavas)",
        "Rahu in Upachaya Houses (3, 6, 10, 11) with Benefic Aspect",
        "Defeats rivals, overcomes debt/disease, and drives self-made worldly triumph.",
        f"Rahu in {rahu_house}H (Upachaya={rahu_upachaya}), benefic_link={rahu_has_benefic_link}",
        "Vol. 2, Ch. 54.25 & 57.3",
    )
    _add_rule(
        "NOD-04",
        rahu_house == 6 and ketu_house == 12,
        "D1 (6/12 Nodal Axis)",
        "Rahu in 6th House + Ketu in 12th House (Axis Pairing)",
        "Competitive mastery in daily work paired with deep spiritual detachment/moksha pull.",
        f"Rahu={rahu_house}H, Ketu={ketu_house}H",
        "Vol. 1, Ch. 17 & 23",
    )
    _add_rule(
        "NOD-05",
        (rahu_house in (1, 7)) and not (rahu_has_benefic_link and ketu_has_benefic_or_1l),
        "D1 (1/7 Nodal Axis)",
        "Rahu in 1st / Ketu in 7th (or vice versa) without Benefic Relief",
        "Identity vs. relationship tension; requires conscious boundaries and partner autonomy.",
        f"Rahu={rahu_house}H, Ketu={ketu_house}H, benefic_relief={rahu_has_benefic_link and ketu_has_benefic_or_1l}",
        "Vol. 1, Ch. 11 & 18",
    )
    _add_rule(
        "NOD-06",
        rahu_house in (4, 10),
        "D1 (4/10 Nodal Axis)",
        "Rahu in 4th / Ketu in 10th (or vice versa)",
        "Relocation away from homeland or unconventional career shifts; build inner grounding.",
        f"Rahu={rahu_house}H ({SIGN_NAMES[rahu_sign]}), Ketu={ketu_house}H ({SIGN_NAMES[ketu_sign]})",
        "Vol. 1, Ch. 14 & 20",
    )
    _add_rule(
        "NOD-07",
        bool(grahana_contacts),
        "D1 (Luminaries + Nodes)",
        "Sun or Moon conjoined with Rahu/Ketu (Grahana Contact)",
        "Amplifies mental anxiety (Manoruga) or authority friction; regulate sleep & breath.",
        "; ".join(grahana_contacts) or "No Luminary-Node conjunction",
        "Vol. 2, Ch. 55.17 & 59.45",
    )
    _add_rule(
        "NOD-08",
        nodal_maraka_link,
        "D1 (Maraka Axis)",
        "Rahu/Ketu in 2nd or 7th House OR conjoined with 2nd/7th Lords",
        "Apamrityu Bhaya (acute health/financial vulnerability) in Bhukti; apply Shanti.",
        f"Rahu={rahu_house}H, Ketu={ketu_house}H, MarakaL={sorted(maraka_lords)}, Conjoined={rahu_conj + ketu_conj}",
        "Vol. 2, Ch. 54.30, 56.12, 57.7",
    )
    _add_rule(
        "NOD-09",
        bool(rahu_d9_auspicious or ketu_d9_auspicious),
        "D9 (Navamsa Dignity)",
        "Rahu/Ketu placed in Shubha, Mitra, or Tunga Navamsa",
        "Bestows bodily health (Deharogya), mental peace, and lasting status elevation.",
        f"D9 Rahu={SIGN_NAMES.get(rahu_d9_sign, 'N/A')} ({rahu_d9_dignity}), D9 Ketu={SIGN_NAMES.get(ketu_d9_sign, 'N/A')} ({ketu_d9_dignity})",
        "Vol. 2, Ch. 54.24 & 57.3",
    )
    _add_rule(
        "NOD-10",
        vargottama_nodes,
        "D1 & D9 Synthesis",
        "Rahu/Ketu Vargottama (Same sign axis in D1 and D9)",
        "High karmic consistency; turns unconventional traits into lifelong mastery.",
        f"D1 Rahu={SIGN_NAMES[rahu_sign]} vs D9 Rahu={SIGN_NAMES.get(rahu_d9_sign, 'N/A')}",
        "Vol. 1, Ch. 6-7",
    )
    _add_rule(
        "NOD-11",
        d12_rinanubandha_active,
        "D12 (Dwadasamsa)",
        "Rahu/Ketu afflicting D12 Lagna/Luminaries without Jupiter",
        "Inherited ancestral stress (Rinanubandha); resolve via lineage honors & charity.",
        f"D12 afflicted points={d12_afflicted_points or 'None'}",
        "Vol. 1, Ch. 6 & Vol. 2, Ch. 86",
    )
    _add_rule(
        "NOD-12",
        rahu_md_rahu_ad_royal,
        "Vimshottari Dasha",
        "Rahu MD / Rahu AD with Rahu in Cancer, Virgo, Scorpio, or Sagittarius",
        "Royal honor, business gains, and westward/foreign travel (Prayanam Pashchime).",
        f"MD/AD={md or '-'}/{ad or '-'}, Rahu sign={SIGN_NAMES[rahu_sign]}",
        "Vol. 2, Ch. 57, Shloka 1-2",
        status_override=("TRIGGERED" if rahu_md_rahu_ad_royal else ("STANDBY" if not (md and ad) else "NOT_TRIGGERED")),
    )
    _add_rule(
        "NOD-13",
        rahu_md_jup_ad_waxing,
        "Vimshottari Dasha",
        "Rahu MD / Jupiter AD with Jupiter strong in Kendra/Trikona/Own Sign",
        "Daily waxing-moon growth (Dine dine vriddhi), wealth, wisdom, and pilgrimage.",
        f"MD/AD={md or '-'}/{ad or '-'}, Jupiter strong={jup_strong}",
        "Vol. 2, Ch. 57, Shloka 8-13",
        status_override=("TRIGGERED" if rahu_md_jup_ad_waxing else ("STANDBY" if not (md and ad) else "NOT_TRIGGERED")),
    )
    _add_rule(
        "NOD-14",
        rahu_md_sat_ad_strain,
        "Vimshottari Dasha",
        "Rahu MD / Saturn AD with Saturn in 6/8/12 from Rahu",
        "Foreign wandering, joint/digestive strain (Gulma), and dispute; pace workload.",
        f"MD/AD={md or '-'}/{ad or '-'}, Saturn_from_Rahu={sat_from_rahu}H",
        "Vol. 2, Ch. 57, Shloka 27-28",
        status_override=("TRIGGERED" if rahu_md_sat_ad_strain else ("STANDBY" if not (md and ad) else "NOT_TRIGGERED")),
    )
    _add_rule(
        "NOD-15",
        rahu_md_ketu_ad_chhidra,
        "Vimshottari Dasha",
        "Rahu MD / Ketu AD (Chhidra Dasha-Sandhi) without Benefic link",
        "Restless travel, Vata-Jvara fever, and fatigue; prioritize rest and Rudra/Mrityunjaya.",
        f"MD/AD={md or '-'}/{ad or '-'}, Ketu benefic/1L link={ketu_has_benefic_or_1l}",
        "Vol. 2, Ch. 57, Shloka 40-45",
        status_override=("TRIGGERED" if rahu_md_ketu_ad_chhidra else ("STANDBY" if not (md and ad) else "NOT_TRIGGERED")),
    )
    _add_rule(
        "NOD-16",
        rahu_md_ven_ad_prameha,
        "Vimshottari Dasha",
        "Rahu MD / Venus AD with Venus in 6/8/12 from Rahu or with Malefics",
        "Metabolic/urinary strain (Prameha), domestic friction, or penalties; detox & charity.",
        f"MD/AD={md or '-'}/{ad or '-'}, Venus_from_Rahu={ven_from_rahu}H, with_malefics={ven_with_malefics}",
        "Vol. 2, Ch. 57, Shloka 51-57",
        status_override=("TRIGGERED" if rahu_md_ven_ad_prameha else ("STANDBY" if not (md and ad) else "NOT_TRIGGERED")),
    )
    _add_rule(
        "NOD-17",
        sun_md_rahu_ad_2mo,
        "Vimshottari Dasha",
        "Sun MD / Rahu AD (Kendra/Trikona Rahu in Benefic Navamsa)",
        "First 2 months bring turbulence/loss, followed by sustained recovery and success.",
        f"MD/AD={md or '-'}/{ad or '-'}, Rahu={rahu_house}H, D9_auspicious={rahu_d9_auspicious}",
        "Vol. 2, Ch. 54, Shloka 23-24",
        status_override=("TRIGGERED" if sun_md_rahu_ad_2mo else ("STANDBY" if not (md and ad) else "NOT_TRIGGERED")),
    )
    _add_rule(
        "NOD-18",
        jup_md_rahu_ad_5mo,
        "Vimshottari Dasha",
        "Jupiter MD / Rahu AD (Kendra/Trikona/9th Rahu with Benefic link)",
        "First 5 months yield rapid wealth, distant travel, and leadership authority.",
        f"MD/AD={md or '-'}/{ad or '-'}, Rahu={rahu_house}H, benefic_link={rahu_has_benefic_link}",
        "Vol. 2, Ch. 58, Shloka 71-74",
        status_override=("TRIGGERED" if jup_md_rahu_ad_5mo else ("STANDBY" if not (md and ad) else "NOT_TRIGGERED")),
    )
    _add_rule(
        "NOD-19",
        sat_md_rahu_ad_gajanta,
        "Vimshottari Dasha",
        "Saturn MD / Rahu AD with Rahu in 1, 2, 4, 5, 6, 9, or 12",
        "Confers Gajanta Aishwarya (high prosperity and recognition) despite Saturn's rigor.",
        f"MD/AD={md or '-'}/{ad or '-'}, Rahu={rahu_house}H ({SIGN_NAMES[rahu_sign]})",
        "Vol. 2, Ch. 59, Shloka 67",
        status_override=("TRIGGERED" if sat_md_rahu_ad_gajanta else ("STANDBY" if not (md and ad) else "NOT_TRIGGERED")),
    )
    _add_rule(
        "NOD-20",
        ketu_md_depletion,
        "Vimshottari Dasha",
        "Ketu MD / Bhukti Lord in 8/12 from Ketu or conjoined with 8th Lord",
        "Sudden physical depletion, hidden ailments, or detachment; ground via routine.",
        f"MD/AD={md or '-'}/{ad or '-'}, AD_from_Ketu={ad_from_ketu or 'N/A'}",
        "Vol. 2, Ch. 57.41 & 58.33",
        status_override=("TRIGGERED" if ketu_md_depletion else ("STANDBY" if not (md and ad) else "NOT_TRIGGERED")),
    )
    _add_rule(
        "NOD-21",
        rahu_chara_swakshetra_active,
        "Chara Dasha (Rashi)",
        "Chara Dasha starting in Aquarius/Pisces/Aries/Taurus for Rahu",
        "Rahu acts as in own domain (Swakshetra rule), delivering stable, auspicious results.",
        f"Rahu={SIGN_NAMES[rahu_sign]}, Lagna={SIGN_NAMES[lagna_sign]} (Domain: Aquarius..Taurus)",
        "Vol. 2, Ch. 52, Shloka 42",
    )
    _add_rule(
        "NOD-22",
        ketu_chara_swakshetra_active,
        "Chara Dasha (Rashi)",
        "Chara Dasha starting in Scorpio/Sagittarius/Capricorn/Aquarius for Ketu",
        "Ketu acts as in own domain (Swakshetra rule), stabilizing spiritual/worldly outcomes.",
        f"Ketu={SIGN_NAMES[ketu_sign]}, Lagna={SIGN_NAMES[lagna_sign]} (Domain: Scorpio..Aquarius)",
        "Vol. 2, Ch. 52, Shloka 42",
    )
    _add_rule(
        "NOD-23",
        True,
        "Chara Dasha (Rashi)",
        "Chara Dasha of Rashi with Rahu in 10th House from Dasha Rashi",
        "Punyatirthatanam: Auspicious pilgrimage, meritorious travel, and ethical uplift.",
        f"Active Punyatirthatanam Rashi: {SIGN_NAMES[chara_pilgrimage_rashi]} (Rahu is 10th in {SIGN_NAMES[rahu_sign]})",
        "Vol. 2, Ch. 52, Shloka 64",
    )
    _add_rule(
        "NOD-24",
        bool(rahu_dashante_signs),
        "Chara Dasha (Rashi)",
        "End phase (Dashante) of Rahu-occupied or Rahu-ruled Rashi Dasha",
        "Sudden relocation, reset, or loss if malefics trine; avoid speculative overreach.",
        f"Dashante caution Rashis: {[SIGN_NAMES[s] for s in rahu_dashante_signs] or 'None'}",
        "Vol. 2, Ch. 52, Shloka 46-47",
    )
    _add_rule(
        "NOD-25",
        gochara_axis_shift_active,
        "Gochara (18-Mo Shift)",
        "Gochara Rahu/Ketu transiting Natal Lagna/7th, Moon, or Dasha Lord",
        "Externalizes dormant natal nodal axis themes into decisive life/health turning points.",
        module_4_timing["gochara_18mo_axis_shift"]["summary"],
        "Vol. 2, Ch. 52.17 & 53.36",
        status_override=("TRIGGERED" if gochara_axis_shift_active else ("STANDBY" if not transits else "NOT_TRIGGERED")),
    )

    # =========================================================================
    # WEIGHTED NODAL ALIGNMENT SCORE & MACRO VERDICT
    # =========================================================================
    score = 60
    if nodal_kendra_raja_yoga or nodal_trikona_raja_yoga:
        score += 12
    if rahu_upachaya:
        score += 8
    if rahu_disp_strong:
        score += 6
    if ketu_disp_strong:
        score += 4
    if rahu_d9_auspicious:
        score += 8
    if vargottama_nodes:
        score += 6
    if grahana_contacts:
        score -= 8
    if nodal_maraka_link:
        score -= 8
    if d12_rinanubandha_active:
        score -= 6
    if mitigations:
        score += min(10, len(mitigations) * 3)
    score = max(12, min(98, score))

    if (nodal_kendra_raja_yoga or nodal_trikona_raja_yoga) and score >= 72:
        macro_verdict = "High-Voltage Nodal Raja Yoga — Magnetic Catalyst for Breakthroughs"
    elif rahu_house == 6 and ketu_house == 12:
        macro_verdict = "Classical 6/12 Power Axis — Competitive Mastery & Spiritual Liberation"
    elif score >= 62:
        macro_verdict = "Constructive Nodal Polarity — Grounded Execution Unlocks Growth"
    else:
        macro_verdict = "Intense Karmic Nodal Axis — Daily Circadian Anchors & BPHS Shanti Advised"

    triggered_rules = [r for r in rules if r["triggered"]]

    return {
        "status": "ok",
        "source_text": "Brihat Parashara Hora Shastra (Vol. 1 & 2, Dr. Suresh Chandra Mishra Ed.)",
        "summary": {
            "macro_verdict": macro_verdict,
            "nodal_alignment_score": score,
            "axis": axis_profile["axis"],
            "rahu_position": f"{rahu_house}H {SIGN_NAMES[rahu_sign]} ({_dignity_label('Rahu', rahu_sign)})",
            "ketu_position": f"{ketu_house}H {SIGN_NAMES[ketu_sign]} ({_dignity_label('Ketu', ketu_sign)})",
            "raja_yoga_catalyst_active": bool(nodal_kendra_raja_yoga or nodal_trikona_raja_yoga),
            "guru_chandala_status": guru_chandala_verdict,
            "rules_audited": len(rules),
            "rules_triggered": len(triggered_rules),
        },
        "module_1_core_polarity": module_1_core,
        "module_2_axis_organ_reactions": module_2_axis,
        "module_3_vargas_d9_d12": module_3_vargas,
        "module_4_timing_gochara": module_4_timing,
        "module_5_yogas_shanti": module_5_yogas_shanti,
        "module_6_astromedical_human": module_6_astromedical_human,
        "module_7_rules": rules,
        "triggered_rules": triggered_rules,
    }
