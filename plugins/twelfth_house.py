#!/usr/bin/env python3
"""
plugins/twelfth_house.py
Complete Brihat Parashara Hora Shastra (BPHS Vol. 1 & 2, Dr. Suresh Chandra Mishra Ed.)
12th House (Vyaya / Videsha / Moksha / Shayana Bhava) Macro Engine & 25-Rule Auditor (VYA-01..VYA-25).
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

MOVABLE_SIGNS = {1, 4, 7, 10}
FIXED_SIGNS = {2, 5, 8, 11}
DUAL_SIGNS = {3, 6, 9, 12}

SEVEN_PLANETS = ("Sun", "Moon", "Mars", "Mercury", "Jupiter", "Venus", "Saturn")
NINE_PLANETS = ("Sun", "Moon", "Mars", "Mercury", "Jupiter", "Venus", "Saturn", "Rahu", "Ketu")
KAKSHYA_LORDS = ("Saturn", "Jupiter", "Mars", "Sun", "Venus", "Mercury", "Moon", "Lagna")

TWELFTH_LORD_IN_HOUSE: Dict[int, str] = {
    1: "Spends heavily on self/health/personal pursuits; prone to weak constitution, Kapha/Vata imbalance, or wandering from birthplace; charitable/detached if aspected by benefics.",
    2: "Expenditure on family (kutumba) and religious charity; if afflicted by malefics, drains accumulated wealth, causes harsh speech, and left-eye vulnerability.",
    3: "Separation/loss regarding younger siblings; expenditure on short travel, effort, or communication; watch ear/throat vulnerability if afflicted.",
    4: "Expenditure/detachment regarding mother, property, home, and conveyances; strong indicator of settling away from homeland (Videsha Vasa) or rented/institutional residence.",
    5: "Expenditure or anxiety concerning progeny/education and detachment from speculation; benefic association promotes mantra-siddhi, pilgrimage, and charitable intellect.",
    6: "Vipareeta Raja Yoga (Vimala): Losses/expenses defeat enemies and clear debts. BPHS caveat: if weak/afflicted without benefic aspect, triggers litigation, enemy losses, or hospitalization.",
    7: "Expenditure via spouse/partnerships; marital detachment or separation if afflicted; residence in distant lands post-marriage; vitality drain if weak.",
    8: "Vipareeta Raja Yoga (Dusthana-in-Dusthana): Confers longevity, inheritance/unearned gains, truthful speech, and spiritual depth when unafflicted; with Marakas/malefics causes chronic hidden ailments or hospitalization.",
    9: "Expenditure on dharma, pilgrimages (tirtha-yatra), and charities; foreign residence for higher learning/spirituality; ideological distance from father/preceptor if afflicted.",
    10: "Expenditure via career, state service, or public works; foreign career assignments; philanthropic, hospital, or ashram-linked vocation; limited comfort from paternal inheritance.",
    11: "Gains from foreign lands, distant trade, or hidden sources; high expenses offset income, making liquid savings retention difficult unless 2L/11L are strong.",
    12: "Own Sign (Vyaya): High expenditure on auspicious, royal, or religious causes; strong Moksha inclination; protects bed comforts (Shayana Sukha) and peaceful sleep if unafflicted.",
}

PLANET_IN_12H_EFFECTS: Dict[str, str] = {
    "Sun": "Expenditure via government/state penalties, separation from father, weak eyesight (left eye), and living away from birthplace; spiritual detachment if own/exalted.",
    "Moon": "Waxing Moon grants charity, compassion, peaceful sleep, and spiritual depth; Waning/afflicted Moon causes restlessness, insomnia, emotional isolation, and phlegmatic disorders.",
    "Mars": "Sudden/impulsive financial losses, eye issues, heated marital bed friction (Kuja Dosha factor, Vol. 2 Ch. 83), and vulnerability to confinement or surgical injury if afflicted.",
    "Mercury": "Expenditure on learning, writing, and travel; commercial/diplomatic dealings in distant lands; nervous restlessness or speech hesitation if debilitated/combust.",
    "Jupiter": "Auspicious expenditure on dharma, temples, and charity (Sat-Vyaya); strong spiritual inclination toward Moksha; shields against severe poverty or confinement when strong.",
    "Venus": "Classical BPHS Exception: Universally praised in 12H for abundant bed comforts (Shayana Sukha), luxury, wealth, and intimacy; if debilitated/combust/with Rahu-Saturn, watch over-indulgence or reproductive/urinary ailments (Vol. 2 Ch. 57.57).",
    "Saturn": "Heavy unavoidable expenses, isolation, asceticism, chronic foot/joint Vata ailments, and prolonged stay abroad or in secluded institutions; auspicious only in own/exalted sign or benefic aspect.",
    "Rahu": "Foreign residence, unconventional sleep cycles, hidden anxieties, deceit/litigation losses, and sudden exile/confinement risk (Vol. 2 Ch. 57.5-6).",
    "Ketu": "Primary classical indicator of spiritual renunciation, detachment from possessions, and final liberation (Moksha) when supported by Jupiter/9L; otherwise mysterious ailments or isolation.",
}

# Explicit BPHS Vol. 2 (Ch. 54–59) MD/AD Triggers for 12th House Themes (Foreign, Confinement, Displacement)
BPHS_VYAYA_MD_AD: Dict[Tuple[str, str], Dict[str, Any]] = {
    ("Sun", "Moon"): {"houses_from_md": {6, 8, 12}, "theme": "Confinement / Displacement / Wandering", "ref": "Vol. 2, Ch. 54 (Shloka 8-14)", "sutra": "Bandhanam, sthanavichyuti, deshaddesham gamishyati."},
    ("Sun", "Mars"): {"houses_from_md": {8, 12}, "theme": "Confinement / Work Loss", "ref": "Vol. 2, Ch. 54 (Shloka 19-20)", "sutra": "Karagrihe pravesham & karyanasham when Mars is in 8/12 from Sun."},
    ("Sun", "Rahu"): {"houses_from_md": {8, 12}, "theme": "Confinement / Loss of Place", "ref": "Vol. 2, Ch. 54 (Shloka 27)", "sutra": "Bandhanam sthananashashcha karagrihaniveshanam."},
    ("Sun", "Ketu"): {"houses_from_md": {8, 12}, "theme": "Relocation & Foreign Travel", "ref": "Vol. 2, Ch. 54 (Shloka 60-61)", "sutra": "Sthanavichyuti & videshagamanam."},
    ("Moon", "Jupiter"): {"houses_from_md": {6, 8, 12}, "theme": "Foreign Travel / Diet Disturbance", "ref": "Vol. 2, Ch. 55 (Shloka 29)", "sutra": "Videshagamanam & improper diet."},
    ("Moon", "Venus"): {"houses_from_md": {6, 8, 12}, "theme": "Foreign Residence", "ref": "Vol. 2, Ch. 55 (Shloka 62)", "sutra": "Videshavasam (residence in foreign lands)."},
    ("Mars", "Rahu"): {"houses_from_md": {1, 4, 5, 7, 8, 9, 10, 11, 12}, "theme": "Pilgrimage & Foreign Travel (or Confinement if 8/12)", "ref": "Vol. 2, Ch. 56 (Shloka 9, 11)", "sutra": "Gangasnanaphalavaptim videshagamanam (well-placed) / karagrihaniveshanam (8/12)."},
    ("Mars", "Saturn"): {"houses_from_md": {1, 4, 5, 7, 8, 9, 10, 12}, "theme": "Secluded Living / Foreign Journey", "ref": "Vol. 2, Ch. 56 (Shloka 25, 29)", "sutra": "Kshetranivasakrit (8/12) / videshayanam (Kendra/Trikona)."},
    ("Rahu", "Saturn"): {"houses_from_md": {1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12}, "theme": "Western Travel & Foreign Wandering", "ref": "Vol. 2, Ch. 57 (Shloka 24, 28)", "sutra": "Prayanam pashchime bhage & anyadeshadisancharo."},
    ("Rahu", "Venus"): {"houses_from_md": {6, 8, 12}, "theme": "Confinement & State Penalty Loss", "ref": "Vol. 2, Ch. 57 (Shloka 57)", "sutra": "Karagrihapraveshashcha rajadandaddhanakshayah."},
    ("Jupiter", "Mercury"): {"houses_from_md": {6, 8, 12}, "theme": "Multi-Country Foreign Travel", "ref": "Vol. 2, Ch. 58 (Shloka 26)", "sutra": "Videshagamanam & nanadesha paribhramah."},
    ("Saturn", "Ketu"): {"houses_from_md": {1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12}, "theme": "Relocation & Foreign Travel", "ref": "Vol. 2, Ch. 59 (Shloka 17)", "sutra": "Sthanabhransho & videshagamanam."},
    ("Saturn", "Jupiter"): {"houses_from_md": {6, 8, 12}, "theme": "Foreign Travel / Confinement Risk", "ref": "Vol. 2, Ch. 59 (Shloka 74, 79)", "sutra": "Videshagamanam or karagrihapraveshashcha if severely afflicted."},
}


def _house_from(target_sign: int, base_sign: int) -> int:
    return ((target_sign - base_sign) % 12) + 1


def _sign_offset(base_sign: int, steps_1_based: int) -> int:
    return ((base_sign - 1 + (steps_1_based - 1)) % 12) + 1


def _is_dignified(planet: str, sign: int) -> bool:
    return sign in OWN_SIGNS.get(planet, set()) or EXALTATION_SIGNS.get(planet) == sign


def _is_debilitated(planet: str, sign: int) -> bool:
    return DEBILITATION_SIGNS.get(planet) == sign


def _dignity_label(planet: str, sign: int) -> str:
    if EXALTATION_SIGNS.get(planet) == sign:
        return "Exalted"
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


def _rashi_aspected_signs(from_sign: int) -> Set[int]:
    if from_sign in MOVABLE_SIGNS:
        adj = _sign_offset(from_sign, 2)
        return {s for s in FIXED_SIGNS if s != adj}
    if from_sign in FIXED_SIGNS:
        adj = _sign_offset(from_sign, 12)
        return {s for s in MOVABLE_SIGNS if s != adj}
    if from_sign in DUAL_SIGNS:
        return {s for s in DUAL_SIGNS if s != from_sign}
    return set()


def _compute_arudha_pada(base_sign: int, lord_sign: int) -> int:
    """BPHS Vol. 1 Ch. 29 Arudha Pada with exact 1st/7th house exception (+10 signs)."""
    dist = (lord_sign - base_sign) % 12
    raw_pada = ((lord_sign - 1 + dist) % 12) + 1
    rel_house = _house_from(raw_pada, base_sign)
    if rel_house in (1, 7):
        return _sign_offset(raw_pada, 10)
    return raw_pada


def _compute_d12_sign(sign_num: int, deg_in_sign: float) -> int:
    """BPHS Vol. 1 Ch. 6 Dwadasamsa (D12): 12 divisions of 2°30' starting from the sign itself."""
    part = min(11, max(0, int(deg_in_sign // 2.5)))
    return ((sign_num - 1 + part) % 12) + 1


def _drekkana_lord(sign: int, deg_in_sign: float) -> str:
    if deg_in_sign < 10.0:
        d_sign = sign
    elif deg_in_sign < 20.0:
        d_sign = _sign_offset(sign, 5)
    else:
        d_sign = _sign_offset(sign, 9)
    return SIGN_LORDS.get(d_sign, "")


def _navamsa_gana_type(deg_in_sign: float) -> str:
    pada = min(9, int(deg_in_sign // (30.0 / 9.0)) + 1)
    rem = pada % 3
    if rem == 1:
        return "Deva (Benefic)"
    if rem == 2:
        return "Manushya (Balanced)"
    return "Krura/Rakshasa (Intense)"


def _get_sav_for_sign(sav_map: Dict[Any, Any], sign_num: int) -> int:
    if not isinstance(sav_map, dict):
        return 0
    val = sav_map.get(str(sign_num))
    if val is None:
        val = sav_map.get(sign_num)
    try:
        return int(val or 0)
    except (TypeError, ValueError):
        return 0


def _get_bav_for_sign(bav_map: Dict[Any, Any], planet: str, sign_num: int) -> Optional[int]:
    if not isinstance(bav_map, dict):
        return None
    p_data = bav_map.get(planet) or bav_map.get(planet.lower())
    if isinstance(p_data, dict):
        val = p_data.get(str(sign_num))
        if val is None:
            val = p_data.get(sign_num)
        if val is None:
            val = p_data.get(SIGN_NAMES.get(sign_num, ""))
        return int(val) if val is not None else None
    if isinstance(p_data, (list, tuple)) and len(p_data) >= 12:
        return int(p_data[sign_num - 1])
    return None


def _extract_natural_benefics_malefics(d1: Dict[str, Dict[str, Any]]) -> Tuple[Set[str], Set[str], bool]:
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

    return benefics, malefics, waxing_moon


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
    if not d1 or "Lagna" not in d1:
        return {"status": "standby", "reason": "Missing D1 planetary positions in chart packet."}

    vargas = packet.get("vargas") or {}
    d9: Dict[str, int] = vargas.get("D9") or packet.get("D9") or {}
    d12_raw: Dict[str, int] = vargas.get("D12") or packet.get("D12") or {}
    sav_map = packet.get("SAV") or {}
    bav_map = packet.get("BAV") or {}

    lagna_info = d1.get("Lagna") or {}
    lagna_sign = int(lagna_info.get("sign_num") or 0)
    if not (1 <= lagna_sign <= 12):
        return {"status": "standby", "reason": "Invalid Lagna sign in D1."}
    lagna_deg = float(lagna_info.get("degree_in_sign") or (float(lagna_info.get("longitude", 0.0)) % 30.0))

    benefics, malefics, waxing_moon = _extract_natural_benefics_malefics(d1)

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

    # Build/fill D12 map cleanly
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

    house_signs = {h: _sign_offset(lagna_sign, h) for h in range(1, 13)}
    house_lords = {h: SIGN_LORDS[house_signs[h]] for h in range(1, 13)}

    h1_lord = house_lords[1]
    h2_lord = house_lords[2]
    h4_lord = house_lords[4]
    h5_lord = house_lords[5]
    h6_lord = house_lords[6]
    h7_lord = house_lords[7]
    h8_lord = house_lords[8]
    h9_lord = house_lords[9]
    h10_lord = house_lords[10]
    h11_lord = house_lords[11]
    h12_sign = house_signs[12]
    h12_lord = house_lords[12]

    h12_lord_sign = p_sign.get(h12_lord, 0)
    h12_lord_house = p_house.get(h12_lord, 0)
    h12_lord_info = d1.get(h12_lord) or {}
    h12_lord_retro = bool(h12_lord_info.get("retrograde", False))
    h12_lord_combust = bool(h12_lord_info.get("combust", False))
    h12_lord_dignity = _dignity_label(h12_lord, h12_lord_sign) if h12_lord_sign else "Unknown"

    occupants_by_sign: Dict[int, List[str]] = {s: [] for s in range(1, 13)}
    aspects_by_sign: Dict[int, List[str]] = {s: [] for s in range(1, 13)}
    for p, s in p_sign.items():
        occupants_by_sign[s].append(p)
        for asp_s in _graha_aspected_signs(p, s):
            aspects_by_sign[asp_s].append(p)

    h12_occupants = occupants_by_sign.get(h12_sign, [])
    h12_aspects = aspects_by_sign.get(h12_sign, [])
    h12_benefics = [p for p in h12_occupants if p in benefics]
    h12_malefics = [p for p in h12_occupants if p in malefics]
    h12_benefic_aspects = [p for p in h12_aspects if p in benefics]
    h12_malefic_aspects = [p for p in h12_aspects if p in malefics]

    h12_lord_conj = [p for p in occupants_by_sign.get(h12_lord_sign, []) if p != h12_lord]
    h12_lord_asp = [p for p in aspects_by_sign.get(h12_lord_sign, []) if p != h12_lord]
    h12_lord_benefic_support = any(p in benefics for p in (h12_lord_conj + h12_lord_asp))
    h12_lord_malefic_pressure = any(p in malefics for p in (h12_lord_conj + h12_lord_asp))
    h12_lord_afflicted = bool(
        h12_lord_malefic_pressure
        or h12_lord_combust
        or (h12_lord_sign and _is_debilitated(h12_lord, h12_lord_sign))
    )

    # 1.3 Constructive (Sat-Vyaya) vs Wasteful (Asat-Vyaya)
    sat_vyaya_signals: List[str] = []
    asat_vyaya_signals: List[str] = []
    if h12_benefics or h12_benefic_aspects:
        sat_vyaya_signals.append(f"Benefic influence on 12H: {sorted(set(h12_benefics + h12_benefic_aspects))}")
    if h12_lord_benefic_support or _is_dignified(h12_lord, h12_lord_sign):
        sat_vyaya_signals.append(f"12L {h12_lord} dignified or benefic-supported")
    if h12_lord_house in (5, 9) or h9_lord in h12_occupants or h5_lord in h12_occupants:
        sat_vyaya_signals.append("Trikona (5th/9th) link channels outflow into dharma, education & pilgrimage")

    if h12_malefics or h12_malefic_aspects:
        asat_vyaya_signals.append(f"Malefic pressure on 12H: {sorted(set(h12_malefics + h12_malefic_aspects))}")
    if h12_lord_afflicted:
        asat_vyaya_signals.append(f"12L {h12_lord} afflicted (dignity={h12_lord_dignity}, combust={h12_lord_combust})")
    if (h6_lord in h12_occupants or h8_lord in h12_occupants) and not (h12_benefics or h12_benefic_aspects):
        asat_vyaya_signals.append("6L/8L link in 12H without benefic relief (litigation/illness drain risk)")

    if len(sat_vyaya_signals) > len(asat_vyaya_signals):
        expenditure_profile = "Constructive / Dharmic (Sat-Vyaya)"
    elif len(asat_vyaya_signals) > len(sat_vyaya_signals):
        expenditure_profile = "Loss / Drain Caution (Asat-Vyaya)"
    else:
        expenditure_profile = "Mixed (Balanced Outflow — Dasha Dependent)"

    ven_sign = p_sign.get("Venus", 0)
    ven_house = p_house.get("Venus", 0)
    ven_info = d1.get("Venus") or {}
    ven_combust = bool(ven_info.get("combust", False))
    ven_in_12h_strong = (
        ven_house == 12
        and not ven_combust
        and not _is_debilitated("Venus", ven_sign)
        and not any(p in malefics for p in h12_occupants if p != "Venus")
        and not any(p in ("Rahu", "Saturn", "Mars") for p in h12_aspects)
    )
    ven_in_12h_afflicted = (
        ven_house == 12
        and (
            ven_combust
            or _is_debilitated("Venus", ven_sign)
            or any(p in ("Rahu", "Saturn") for p in (h12_occupants + h12_aspects))
        )
    )

    retro_12h_benefics = [
        p for p in h12_benefics if bool((d1.get(p) or {}).get("retrograde", False))
    ]

    module_1_d1 = {
        "twelfth_house_sign": SIGN_NAMES[h12_sign],
        "twelfth_lord": h12_lord,
        "twelfth_lord_house": h12_lord_house,
        "twelfth_lord_sign": SIGN_NAMES.get(h12_lord_sign, ""),
        "twelfth_lord_dignity": h12_lord_dignity,
        "twelfth_lord_retrograde": h12_lord_retro,
        "twelfth_lord_combust": h12_lord_combust,
        "twelfth_lord_phala": TWELFTH_LORD_IN_HOUSE.get(h12_lord_house, ""),
        "twelfth_house_occupants": h12_occupants,
        "twelfth_house_occupant_effects": {p: PLANET_IN_12H_EFFECTS.get(p, "") for p in h12_occupants},
        "twelfth_house_aspects": h12_aspects,
        "benefic_influences_on_12h": sorted(set(h12_benefics + h12_benefic_aspects)),
        "malefic_influences_on_12h": sorted(set(h12_malefics + h12_malefic_aspects)),
        "venus_in_12h_status": (
            "Strong Shayana Sukha Exception Active"
            if ven_in_12h_strong
            else ("Afflicted Venus in 12H (Ch. 57.57 Caution)" if ven_in_12h_afflicted else "Venus not in 12H")
        ),
        "expenditure_profile": expenditure_profile,
        "sat_vyaya_signals": sat_vyaya_signals,
        "asat_vyaya_signals": asat_vyaya_signals,
        "waxing_moon": waxing_moon,
        "retrogression_dasha_note": (
            "Retrograde 12L or benefic in 12H delays foreign relocation/retreat; BPHS Vol. 2 Ch. 53 (15-16) states full results manifest upon resuming direct motion."
            if (h12_lord_retro or retro_12h_benefics)
            else "No retrogression delay on primary 12th house significators."
        ),
    }

    # =========================================================================
    # MODULE 2: DIVISIONAL CHARTS SYNTHESIS (D9 NAVAMSA, D12 DWADASAMSA & AMSHA)
    # =========================================================================
    d9_lagna_sign = int(d9.get("Lagna") or d9.get("Asc") or 0)
    d9_h12_sign = _sign_offset(d9_lagna_sign, 12) if 1 <= d9_lagna_sign <= 12 else 0
    d9_h12_lord = SIGN_LORDS.get(d9_h12_sign, "") if d9_h12_sign else ""
    h12_lord_d9_sign = int(d9.get(h12_lord) or 0)
    h12_lord_d9_dignity = _dignity_label(h12_lord, h12_lord_d9_sign) if h12_lord_d9_sign else "Unknown"
    h12_lord_d9_gana = _navamsa_gana_type(p_deg.get(h12_lord, 0.0))

    vargottama_12_factors: List[str] = []
    if h12_lord_d9_sign and h12_lord_d9_sign == h12_lord_sign:
        vargottama_12_factors.append(f"12L {h12_lord}")
    for p in h12_occupants:
        if int(d9.get(p) or 0) == p_sign.get(p, -1):
            vargottama_12_factors.append(p)

    h12_lord_neecha_or_krura_d9 = bool(
        (h12_lord_d9_sign and (_is_debilitated(h12_lord, h12_lord_d9_sign) or h12_lord_d9_dignity == "Enemy"))
        or ("Krura" in h12_lord_d9_gana)
    )
    h12_lord_purna_d9 = bool(
        h12_lord_d9_sign and _is_dignified(h12_lord, h12_lord_d9_sign)
    )

    d12_lagna_sign = int(d12.get("Lagna") or 0)
    d12_h12_sign = _sign_offset(d12_lagna_sign, 12) if 1 <= d12_lagna_sign <= 12 else 0
    d12_h12_lord = SIGN_LORDS.get(d12_h12_sign, "") if d12_h12_sign else ""
    h12_lord_d12_sign = int(d12.get(h12_lord) or 0)
    h12_lord_d12_dignity = _dignity_label(h12_lord, h12_lord_d12_sign) if h12_lord_d12_sign else "Unknown"

    module_2_vargas = {
        "d9_lagna_sign": SIGN_NAMES.get(d9_lagna_sign, ""),
        "d9_twelfth_sign": SIGN_NAMES.get(d9_h12_sign, ""),
        "d9_twelfth_lord": d9_h12_lord,
        "d1_12l_in_d9": {
            "sign": SIGN_NAMES.get(h12_lord_d9_sign, ""),
            "dignity": h12_lord_d9_dignity,
            "navamsa_gana": h12_lord_d9_gana,
            "dasha_grade": (
                "Sampurna/Purna (Swavarga/Tungamsha)"
                if h12_lord_purna_d9
                else ("Adhama/Rikta Caution (Neecha/Enemy/Krura)" if h12_lord_neecha_or_krura_d9 else "Madhyama (Moderate)")
            ),
        },
        "vargottama_12th_factors": vargottama_12_factors,
        "d12_dwadasamsa_karmic_debt": {
            "d12_lagna_sign": SIGN_NAMES.get(d12_lagna_sign, ""),
            "d12_twelfth_sign": SIGN_NAMES.get(d12_h12_sign, ""),
            "d12_twelfth_lord": d12_h12_lord,
            "d1_12l_in_d12_sign": SIGN_NAMES.get(h12_lord_d12_sign, ""),
            "d1_12l_in_d12_dignity": h12_lord_d12_dignity,
            "rinanubandha_note": (
                "Strong ancestral spiritual merit supports peaceful fulfillment of parental/charitable rites."
                if h12_lord_d12_dignity in ("Exalted", "Own Sign", "Friendly")
                else "Indicates inherited karmic obligations (Rinanubandha) requiring mindful parental seva and charity."
            ),
        },
    }

    # =========================================================================
    # MODULE 3: ARUDHA LAGNA (AL) & VYAYA PADA (A12 / UL) (Vol. 1 Ch. 29-30)
    # =========================================================================
    al_sign = _compute_arudha_pada(lagna_sign, p_sign.get(h1_lord, lagna_sign))
    a12_sign = _compute_arudha_pada(h12_sign, p_sign.get(h12_lord, h12_sign))
    a12_lord = SIGN_LORDS[a12_sign]
    a12_house_from_al = _house_from(a12_sign, al_sign)
    a12_2nd_sign = _sign_offset(a12_sign, 2)

    def _pada_influences(target_sign: int) -> Dict[str, List[str]]:
        occ = occupants_by_sign.get(target_sign, [])
        graha_asp = aspects_by_sign.get(target_sign, [])
        rashi_asp = [p for s in _rashi_aspected_signs(target_sign) for p in occupants_by_sign.get(s, [])]
        all_inf = sorted(set(occ + graha_asp + rashi_asp))
        return {
            "occupants": occ,
            "graha_aspects": graha_asp,
            "rashi_aspects": sorted(set(rashi_asp)),
            "benefics": [p for p in all_inf if p in benefics],
            "malefics": [p for p in all_inf if p in malefics],
        }

    a12_inf = _pada_influences(a12_sign)
    a12_2nd_inf = _pada_influences(a12_2nd_sign)

    a12_status_relation = (
        "Supportive (A12 in Kendra/Trikona/11th from AL: expenses enhance status & foreign reach)"
        if a12_house_from_al in (1, 4, 5, 7, 9, 10, 11)
        else (
            "Challenging (A12 in 6th/8th from AL: public loss, asset disputes, or forced relocation risk)"
            if a12_house_from_al in (6, 8)
            else "Neutral (A12 in 2nd/3rd/12th from AL)"
        )
    )
    a12_6_8_malefic_risk = (a12_house_from_al in (6, 8)) and bool(a12_inf["malefics"])
    a12_2nd_protected = bool(a12_2nd_inf["benefics"])
    a12_state_exile_risk = (
        any(p in ("Rahu", "Saturn", "Sun") for p in a12_inf["occupants"])
        and not bool(a12_inf["benefics"])
    )

    module_3_padas = {
        "arudha_lagna_al_sign": SIGN_NAMES[al_sign],
        "vyaya_pada_a12_ul_sign": SIGN_NAMES[a12_sign],
        "vyaya_pada_lord": a12_lord,
        "a12_house_from_al": a12_house_from_al,
        "al_a12_relation_verdict": a12_status_relation,
        "a12_influences": a12_inf,
        "a12_state_exile_caution": a12_state_exile_risk,
        "second_from_a12": {
            "sign": SIGN_NAMES[a12_2nd_sign],
            "influences": a12_2nd_inf,
            "reserves_protected_by_benefics": a12_2nd_protected,
        },
    }

    # =========================================================================
    # MODULE 4: TIMING OF 12TH HOUSE EVENTS (VIMSHOTTARI, CHARA, KALACHAKRA — Vol. 2 Ch. 51-60)
    # =========================================================================
    dasha_cur = _extract_active_dasha(packet)
    md = dasha_cur["mahadasha"]
    ad = dasha_cur["antardasha"]

    md_sign = p_sign.get(md, 0) if md else 0
    ad_sign = p_sign.get(ad, 0) if ad else 0
    ad_from_md = _house_from(ad_sign, md_sign) if (md_sign and ad_sign) else 0
    ad_from_lagna = p_house.get(ad, 0) if ad else 0

    explicit_md_ad_hit = None
    if md and ad and (md, ad) in BPHS_VYAYA_MD_AD:
        spec = BPHS_VYAYA_MD_AD[(md, ad)]
        if ad_from_md in spec["houses_from_md"] or ad_from_lagna in (6, 8, 12):
            explicit_md_ad_hit = {
                "pair": f"{md} MD / {ad} AD",
                "ad_house_from_md": ad_from_md,
                "theme": spec["theme"],
                "sutra": spec["sutra"],
                "bphs_ref": spec["ref"],
            }

    ad_in_dusthana_from_md_malefic = bool(
        ad_from_md in (6, 8, 12)
        and (
            ad in malefics
            or ad == h12_lord
            or any(p in malefics for p in (occupants_by_sign.get(ad_sign, []) + aspects_by_sign.get(ad_sign, [])) if p != ad)
        )
    )
    sun_md_mars_rahu_confinement = bool(
        md == "Sun"
        and ad in ("Mars", "Rahu")
        and ad_from_md in (8, 12)
    )

    primary_12h_dasha_triggers: List[str] = []
    for cand in [h12_lord, a12_lord, d9_h12_lord] + h12_occupants + ["Rahu", "Ketu"]:
        if cand and cand not in primary_12h_dasha_triggers:
            primary_12h_dasha_triggers.append(cand)

    # Chara Dasha (Vol. 2 Ch. 52 Shloka 58, 59-60, 64)
    chara_dhanakshaya_signs: List[int] = []
    chara_videsha_signs: List[int] = []
    chara_pilgrimage_signs: List[int] = []
    rahu_sign = p_sign.get("Rahu", 0)
    ketu_sign = p_sign.get("Ketu", 0)
    h8_lord_sign = p_sign.get(h8_lord, 0)

    for s in range(1, 13):
        s_lord = SIGN_LORDS[s]
        s_lord_sign = p_sign.get(s_lord, 0)
        # Shloka 58: Dasha Rashi lord placed in 12th from the Dasha Rashi
        if s_lord_sign and _house_from(s_lord_sign, s) == 12:
            chara_dhanakshaya_signs.append(s)
        # Shloka 59-60: 8L, 12L, Rahu or Ketu occupy or trine (1, 5, 9) the Dasha Rashi
        trines = {s, _sign_offset(s, 5), _sign_offset(s, 9)}
        if any(ts in trines for ts in (h12_lord_sign, h8_lord_sign, rahu_sign, ketu_sign) if ts):
            chara_videsha_signs.append(s)
        # Shloka 64: Rahu in 10th from Dasha Rashi -> Punyatirthatanam
        if rahu_sign and _house_from(rahu_sign, s) == 10:
            chara_pilgrimage_signs.append(s)

    # Kalachakra Dasha (Vol. 2 Ch. 51 Shloka 17, 31, 51)
    moon_d9_sign = int(d9.get("Moon") or 0)
    kalachakra_dirgha_yatra_active = moon_d9_sign in (5, 11) or d9_lagna_sign in (5, 11)

    module_4_timing = {
        "primary_vimshottari_triggers": primary_12h_dasha_triggers,
        "current_mahadasha": md or "Not supplied in packet",
        "current_antardasha": ad or "Not supplied in packet",
        "ad_house_from_md": ad_from_md or None,
        "explicit_bphs_vyaya_md_ad_match": explicit_md_ad_hit,
        "ad_dusthana_from_md_trigger": ad_in_dusthana_from_md_malefic,
        "sun_md_mars_rahu_confinement_risk": sun_md_mars_rahu_confinement,
        "chara_dasha_triggers": {
            "dhanakshaya_signs_shloka_58": [SIGN_NAMES[s] for s in chara_dhanakshaya_signs],
            "videsha_bhramana_signs_shloka_59_60": [SIGN_NAMES[s] for s in chara_videsha_signs],
            "punyatirthatanam_pilgrimage_signs_shloka_64": [SIGN_NAMES[s] for s in chara_pilgrimage_signs],
        },
        "kalachakra_dasha_triggers": {
            "dirgha_yatra_pisces_navamsa_active": kalachakra_dirgha_yatra_active,
            "moon_d9_sign": SIGN_NAMES.get(moon_d9_sign, ""),
            "twelfth_from_lagna_transition_sign": SIGN_NAMES[h12_sign],
        },
    }

    # =========================================================================
    # MODULE 5: CLASSICAL 12H YOGAS, VIPAREETA RAJA YOGA, MOKSHA, BANDHANA & BHANGA
    # =========================================================================
    # 5.1 Foreign Residence & Long Travel (Videsha Yoga)
    h4_lord_house = p_house.get(h4_lord, 0)
    parivartana_4_12 = (h4_lord_house == 12 and h12_lord_house == 4 and h4_lord != h12_lord)
    videsha_12l_placement = h12_lord_house in (4, 7, 9, 10)
    videsha_4l_in_12 = (h4_lord_house == 12)
    movable_count = sum(
        1 for s in (lagna_sign, house_signs[4], h12_sign, h12_lord_sign) if s in MOVABLE_SIGNS
    )
    movable_rahu_moon_accel = (
        movable_count >= 2
        and (
            p_house.get("Rahu") in (1, 4, 9, 12)
            or p_house.get("Moon") in (1, 4, 9, 12)
            or rahu_sign == h12_lord_sign
        )
    )
    videsha_yoga_active = bool(videsha_12l_placement or videsha_4l_in_12 or parivartana_4_12 or movable_rahu_moon_accel)

    # 5.2 Pravrajya & Moksha Yogas (Vol. 2 Ch. 82)
    four_plus_12_9_10 = False
    for s in range(1, 13):
        seven_here = [p for p in occupants_by_sign[s] if p in SEVEN_PLANETS]
        if len(seven_here) >= 4:
            disp = SIGN_LORDS[s]
            disp_ok = not bool((d1.get(disp) or {}).get("combust", False)) and not _is_debilitated(disp, p_sign.get(disp, 0))
            involves_spiritual_lords = any(l in seven_here for l in (h12_lord, h9_lord, h10_lord))
            if disp_ok and involves_spiritual_lords:
                four_plus_12_9_10 = True

    moon_sign = p_sign.get("Moon", 0)
    sat_sign = p_sign.get("Saturn", 0)
    sat_house = p_house.get("Saturn", 0)
    moon_drek_lord = _drekkana_lord(moon_sign, p_deg.get("Moon", 0.0)) if moon_sign else ""
    sat_aspects_moon = bool(moon_sign and (sat_sign == moon_sign or moon_sign in _graha_aspected_signs("Saturn", sat_sign)))
    pravrajya_sat_moon = bool(sat_house in (1, 12) and sat_aspects_moon and moon_drek_lord in ("Saturn", "Mars"))
    pravrajya_yoga_active = bool(four_plus_12_9_10 or pravrajya_sat_moon)

    jup_sign = p_sign.get("Jupiter", 0)
    jup_on_12h = (jup_sign == h12_sign) or (h12_sign in _graha_aspected_signs("Jupiter", jup_sign))
    jup_on_12l = (jup_sign == h12_lord_sign) or (h12_lord_sign in _graha_aspected_signs("Jupiter", jup_sign))
    ketu_in_12h = (p_house.get("Ketu") == 12)
    moksha_ketu_jupiter = bool(ketu_in_12h and jup_on_12h)
    moksha_benefic_vargottama = bool(h12_benefics and (f"12L {h12_lord}" in vargottama_12_factors or _is_dignified(h12_lord, h12_lord_sign)))
    moksha_yoga_active = bool(moksha_ketu_jupiter or moksha_benefic_vargottama)

    # 5.3 Bandhana Yoga (Confinement / Hospitalization) & Uncontrolled Drain
    def _equal_malefics_pair(base_s: int, h_a: int, h_b: int) -> bool:
        sa = _sign_offset(base_s, h_a)
        sb = _sign_offset(base_s, h_b)
        ma = len([p for p in occupants_by_sign.get(sa, []) if p in malefics])
        mb = len([p for p in occupants_by_sign.get(sb, []) if p in malefics])
        return ma > 0 and ma == mb

    lagna_benefic_shield = bool(
        [p for p in occupants_by_sign.get(lagna_sign, []) if p in benefics]
        or [p for p in aspects_by_sign.get(lagna_sign, []) if p in benefics]
    )
    bandhana_lagna_hem = (
        (_equal_malefics_pair(lagna_sign, 2, 12) or _equal_malefics_pair(lagna_sign, 6, 12))
        and not lagna_benefic_shield
    )
    bandhana_moon_hem = bool(
        moon_sign
        and (_equal_malefics_pair(moon_sign, 2, 12) or _equal_malefics_pair(moon_sign, 6, 12))
        and not [p for p in aspects_by_sign.get(moon_sign, []) if p in benefics]
    )
    h1_lord_house = p_house.get(h1_lord, 0)
    bandhana_dusthana_conj = bool(
        h1_lord_house in (6, 8, 12)
        and h12_lord_house == h1_lord_house
        and any(p_house.get(m) == h12_lord_house for m in ("Rahu", "Saturn"))
    )
    bandhana_yoga_active = bool(bandhana_lagna_hem or bandhana_moon_hem or bandhana_dusthana_conj)

    uncontrolled_drain_daridra = bool(
        p_house.get(h2_lord) == 12
        and p_house.get(h11_lord) == 12
        and (
            _is_debilitated(h12_lord, h12_lord_sign)
            or (h12_lord_house == 2 and any(p in ("Rahu", "Mars") for p in h12_lord_conj))
        )
    )

    # 5.4 Vipareeta Raja Yoga (Vimala) & Bhanga / Mitigation
    dusthana_lords = {h6_lord, h8_lord, h12_lord}
    kendra_trikona_non_dusthana_lords = {
        house_lords[h] for h in (1, 4, 5, 7, 9, 10)
    } - dusthana_lords
    kt_interferes_with_12l = any(
        p in kendra_trikona_non_dusthana_lords for p in (h12_lord_conj + h12_lord_asp)
    )
    vry_pure_vimala = bool(
        h12_lord_house in (6, 8)
        and not kt_interferes_with_12l
        and not h12_lord_combust
        and not _is_debilitated(h12_lord, h12_lord_sign)
    )
    vry_afflicted = bool(
        h12_lord_house in (6, 8)
        and (h12_lord_afflicted or any(p in (h2_lord, h7_lord) for p in h12_lord_conj))
    )

    # Mitigation (Bhanga)
    h11_has_benefic = any(p in benefics for p in occupants_by_sign.get(house_signs[11], []))
    h1_has_benefic = any(p in benefics for p in occupants_by_sign.get(lagna_sign, []))
    subhakartari_12h = bool(h11_has_benefic and h1_has_benefic)
    jup_strong = bool(jup_sign and not _is_debilitated("Jupiter", jup_sign) and not bool((d1.get("Jupiter") or {}).get("combust", False)))
    bhanga_reasons: List[str] = []
    if jup_strong and (jup_on_12h or jup_on_12l):
        bhanga_reasons.append("Strong Jupiter aspects/occupies 12H or 12L (converts drain into charitable/dharmic outlay & prevents confinement)")
    if subhakartari_12h:
        bhanga_reasons.append("Subhakartari Yoga (benefics in 11H & 1H hemming 12H protect sleep & stabilize expenses)")
    if f"12L {h12_lord}" in vargottama_12_factors:
        bhanga_reasons.append("Vargottama 12th Lord stabilizes foreign/financial outflows")

    shanti_remedies: List[str] = []
    if bandhana_yoga_active or vry_afflicted or uncontrolled_drain_daridra or h12_lord_afflicted:
        shanti_remedies = [
            "Mrityunjaya Japa (BPHS Vol. 2 Ch. 54-60 & Ch. 87)",
            "Rudra Abhishek & Vishnu Sahasranama Recitation",
            "Charitable Dana (Go / Suvarna / Anna Dana aligned with 12L)",
        ]

    module_5_yogas = {
        "videsha_foreign_yoga": {
            "active": videsha_yoga_active,
            "12l_in_4_7_9_10": videsha_12l_placement,
            "4l_in_12": videsha_4l_in_12,
            "parivartana_4_12": parivartana_4_12,
            "movable_sign_rahu_moon_acceleration": movable_rahu_moon_accel,
        },
        "moksha_and_pravrajya": {
            "pravrajya_active": pravrajya_yoga_active,
            "four_plus_cluster_12_9_10": four_plus_12_9_10,
            "saturn_moon_drekkana_ascetic": pravrajya_sat_moon,
            "moksha_yoga_active": moksha_yoga_active,
            "ketu_12h_jupiter_link": moksha_ketu_jupiter,
        },
        "bandhana_confinement_yoga": {
            "active": bandhana_yoga_active,
            "lagna_hemmed": bandhana_lagna_hem,
            "moon_hemmed": bandhana_moon_hem,
            "dusthana_1l_12l_rahu_saturn": bandhana_dusthana_conj,
        },
        "uncontrolled_drain_daridra": uncontrolled_drain_daridra,
        "vipareeta_raja_yoga": {
            "pure_vimala_active": vry_pure_vimala,
            "afflicted_dusthana_caution": vry_afflicted,
            "kt_lord_interference": kt_interferes_with_12l,
        },
        "bhanga_mitigations": bhanga_reasons,
        "bphs_shanti_remedies": shanti_remedies,
    }

    # =========================================================================
    # MODULE 6: ASHTAKAVARGA & GOCHARA / KAKSHYA VERIFICATION (Ch. 66-72, 53)
    # =========================================================================
    sav_1 = _get_sav_for_sign(sav_map, lagna_sign)
    sav_11 = _get_sav_for_sign(sav_map, house_signs[11])
    sav_12 = _get_sav_for_sign(sav_map, h12_sign)

    sav_chronic_drain = bool(sav_12 > 0 and sav_11 > 0 and sav_12 > sav_11)
    sav_optimal_balance = bool(sav_11 > sav_12 > sav_1 > 0)
    sav_low_12h = bool(0 < sav_12 < 22)

    if sav_optimal_balance:
        sav_balance_verdict = f"Optimal Wealth Balance (11H={sav_11} > 12H={sav_12} > 1H={sav_1}: steady accumulation + auspicious spending)"
    elif sav_chronic_drain:
        sav_balance_verdict = f"Chronic Drain Warning (12H={sav_12} > 11H={sav_11}: expenses chronically outpace income)"
    elif sav_low_12h:
        sav_balance_verdict = f"Low 12H Bindus ({sav_12} < 22: restricts foreign movement & diminishes bed comforts)"
    else:
        sav_balance_verdict = f"Moderate Balance (11H={sav_11}, 12H={sav_12}, 1H={sav_1})"

    venus_bav_12 = _get_bav_for_sign(bav_map, "Venus", h12_sign)
    saturn_bav_12 = _get_bav_for_sign(bav_map, "Saturn", h12_sign)
    jupiter_bav_12 = _get_bav_for_sign(bav_map, "Jupiter", h12_sign)
    lord12_bav_12 = _get_bav_for_sign(bav_map, h12_lord, h12_sign)

    transits = _extract_transit_positions(packet)
    double_transit_12h = False
    rahu_ketu_12h_transit = False
    kakshya_lord_active = ""
    kakshya_bindu_tone = "Standby"
    double_transit_details = "Live transit (Gochara) data not attached; run with live Gochara for exact foreign/retreat window."

    if "Jupiter" in transits and "Saturn" in transits:
        t_jup = transits["Jupiter"]["sign_num"]
        t_sat = transits["Saturn"]["sign_num"]
        targets_12: Set[int] = {s for s in (h12_sign, h12_lord_sign, house_signs[4], house_signs[9]) if 1 <= s <= 12}
        jup_hits = ({t_jup} | _graha_aspected_signs("Jupiter", t_jup)) & targets_12
        sat_hits = ({t_sat} | _graha_aspected_signs("Saturn", t_sat)) & targets_12
        if jup_hits and sat_hits:
            double_transit_12h = True
            t_jup_deg = float(transits["Jupiter"].get("degree_in_sign", 15.0))
            k_idx = min(7, int(t_jup_deg // 3.75))
            kakshya_lord_active = KAKSHYA_LORDS[k_idx]
            if jupiter_bav_12 is not None:
                kakshya_bindu_tone = "Bindu+ (Auspicious Foreign Travel / Pilgrimage)" if jupiter_bav_12 >= 4 else "Bindu- (Expense / Hospitalization Caution)"
            else:
                kakshya_bindu_tone = f"Active in {kakshya_lord_active} Kakshya"
            double_transit_details = (
                f"ACTIVE 12H Double Transit: Jupiter ({SIGN_NAMES[t_jup]}, Kakshya={kakshya_lord_active}) & "
                f"Saturn ({SIGN_NAMES[t_sat]}) activate {[SIGN_NAMES[s] for s in sorted(jup_hits | sat_hits)]} | {kakshya_bindu_tone}."
            )
        else:
            double_transit_details = (
                f"Standby: Transit Jupiter ({SIGN_NAMES[t_jup]}) & Saturn ({SIGN_NAMES[t_sat]}) "
                f"do not simultaneously activate 12H/12L/4H/9H axes."
            )

    if "Rahu" in transits or "Ketu" in transits:
        rk_targets = {h12_sign, h12_lord_sign, house_signs[4]}
        t_ra = (transits.get("Rahu") or {}).get("sign_num")
        t_ke = (transits.get("Ketu") or {}).get("sign_num")
        if t_ra in rk_targets or t_ke in rk_targets:
            rahu_ketu_12h_transit = True

    module_6_av_gochara = {
        "sav_1st_house": sav_1,
        "sav_11th_house": sav_11,
        "sav_12th_house": sav_12,
        "sav_balance_verdict": sav_balance_verdict,
        "venus_bav_in_12th": venus_bav_12,
        "saturn_bav_in_12th": saturn_bav_12,
        "jupiter_bav_in_12th": jupiter_bav_12,
        "lord12_bav_in_12th": lord12_bav_12,
        "double_transit_active": double_transit_12h,
        "rahu_ketu_relocation_transit": rahu_ketu_12h_transit,
        "active_kakshya_lord": kakshya_lord_active,
        "kakshya_bindu_tone": kakshya_bindu_tone,
        "double_transit_details": double_transit_details,
    }

    # =========================================================================
    # MODULE 7: ALGORITHMIC RULE TABLE (VYA-01 TO VYA-25)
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

    sun_or_mars_12h_afflicted = False
    for sm in ("Sun", "Mars"):
        if sm in h12_occupants:
            sm_info = d1.get(sm) or {}
            sm_other_mal = any(p in malefics for p in (h12_occupants + h12_aspects) if p != sm)
            if _is_debilitated(sm, h12_sign) or bool(sm_info.get("combust", False)) or sm_other_mal:
                sun_or_mars_12h_afflicted = True

    _add_rule(
        "VYA-01",
        h12_lord_house == 12 and not h12_lord_afflicted,
        "D1 (12th House/Lord)",
        "12th Lord in 12th House (Own Sign), unafflicted",
        "Auspicious/charitable expenses, peaceful sleep, moksha inclination.",
        f"12L {h12_lord} in {h12_lord_house}H ({SIGN_NAMES.get(h12_lord_sign, '')}), afflicted={h12_lord_afflicted}",
        "Vol. 1, Ch. 24 (12th Lord in 12th)",
    )
    _add_rule(
        "VYA-02",
        h12_lord_house == 4 or parivartana_4_12,
        "D1 (4th & 12th Houses)",
        "12th Lord in 4th House OR 4th-12th Lord Parivartana",
        "Departure from homeland; permanent or long-term foreign settlement.",
        f"12L {h12_lord} in {h12_lord_house}H, 4L {h4_lord} in {h4_lord_house}H, Parivartana={parivartana_4_12}",
        "Vol. 1, Ch. 24 (12th Lord in 4th)",
    )
    _add_rule(
        "VYA-03",
        vry_pure_vimala,
        "D1 (6th/8th/12th)",
        "12th Lord in 6th or 8th House (un-afflicted by Kendra/Trikona lords)",
        "Vipareeta Raja Yoga (Vimala): Gains through adversity, debt/enemy clearance.",
        f"12L {h12_lord} in {h12_lord_house}H, KT_interference={kt_interferes_with_12l}, dignity={h12_lord_dignity}",
        "Vol. 1, Ch. 24 & Ch. 34",
    )
    _add_rule(
        "VYA-04",
        vry_afflicted,
        "D1 (6th/8th/12th)",
        "12th Lord in 6th or 8th House + Malefic Affliction",
        "Chronic litigation, enemy-induced financial loss, or hospitalization.",
        f"12L {h12_lord} in {h12_lord_house}H, afflicted={h12_lord_afflicted}",
        "Vol. 1, Ch. 24",
    )
    _add_rule(
        "VYA-05",
        h12_lord_house in (9, 10) and h12_lord_benefic_support,
        "D1 (9th/10th/12th)",
        "12th Lord in 9th or 10th House with Benefic association",
        "Pilgrimages, charitable institutions, or foreign career/academic success.",
        f"12L {h12_lord} in {h12_lord_house}H, benefic_support={h12_lord_benefic_support}",
        "Vol. 1, Ch. 24",
    )
    _add_rule(
        "VYA-06",
        h12_lord_house == 2 and h12_lord_malefic_pressure,
        "D1 (2nd & 12th)",
        "12th Lord in 2nd House with Malefics",
        "Drain of accumulated family wealth, harsh speech, left-eye affliction.",
        f"12L {h12_lord} in {h12_lord_house}H, malefic_pressure={h12_lord_malefic_pressure}",
        "Vol. 1, Ch. 24",
    )
    _add_rule(
        "VYA-07",
        ven_in_12h_strong,
        "D1 (12th House)",
        "Venus in 12th House (Strong/Unafflicted)",
        "Abundant bed comforts (Shayana Sukha), luxury, and conjugal bliss.",
        f"Venus in {ven_house}H ({_dignity_label('Venus', ven_sign) if ven_sign else 'N/A'}), strong_unafflicted={ven_in_12h_strong}",
        "Vol. 1, Ch. 23 (Vyaya Bhava)",
    )
    _add_rule(
        "VYA-08",
        moksha_ketu_jupiter,
        "D1 (12th House/Jupiter)",
        "Ketu in 12th House + Jupiter Aspect/Conjunction",
        "High spiritual detachment, ashram retreat, and Moksha (liberation) yoga.",
        f"Ketu in {p_house.get('Ketu')}H, Jupiter influences 12H={jup_on_12h}",
        "Vol. 1, Ch. 23 & Vol. 2, Ch. 82",
    )
    _add_rule(
        "VYA-09",
        sun_or_mars_12h_afflicted,
        "D1 (12th House)",
        "Sun or Mars in 12th House (Afflicted/Debilitated)",
        "Government fines, eye disorders, marital bed friction, or surgical expense.",
        f"12H occupants={h12_occupants}, sun_or_mars_afflicted={sun_or_mars_12h_afflicted}",
        "Vol. 1, Ch. 23 & Vol. 2, Ch. 83",
    )
    _add_rule(
        "VYA-10",
        bandhana_yoga_active,
        "D1 (Bandhana Yoga)",
        "Equal Malefics in 2nd & 12th (or 6th & 12th) hemming Lagna/Moon",
        "Bandhana Yoga: Physical confinement, imprisonment, or hospital isolation.",
        f"LagnaHem={bandhana_lagna_hem}, MoonHem={bandhana_moon_hem}, Dusthana1L12L={bandhana_dusthana_conj}",
        "Vol. 1, Ch. 23 & Vol. 2, Ch. 54.27",
    )
    _add_rule(
        "VYA-11",
        four_plus_12_9_10,
        "D1 (Pravrajya Yoga)",
        "4+ Strong Planets conjoined in 1 House (involving 12th/9th/10th lords)",
        "Pravrajya Yoga: Renunciation of worldly life and monastic asceticism.",
        f"4+Cluster(12/9/10)={four_plus_12_9_10}, Sat-Moon={pravrajya_sat_moon}",
        "Vol. 2, Ch. 82 (Pravrajya)",
    )
    _add_rule(
        "VYA-12",
        bool(vargottama_12_factors),
        "D1 & D9 Synthesis",
        "D1 12th Lord or Planet in 12th is Vargottama",
        "Stabilizes expenses; converts foreign/spiritual pursuits into lasting success.",
        f"Vargottama 12H factors: {vargottama_12_factors or 'None'}",
        "Vol. 1, Ch. 6 & Ch. 7 (Varga)",
    )
    _add_rule(
        "VYA-13",
        h12_lord_neecha_or_krura_d9,
        "D9 (Navamsa)",
        "D1 12th Lord placed in Neecha or Krura Navamsa",
        "Severe financial depletion, exile, or distress during 12th lord's Dasha.",
        f"12L {h12_lord} in D9 {SIGN_NAMES.get(h12_lord_d9_sign, '')} ({h12_lord_d9_dignity}, {h12_lord_d9_gana})",
        "Vol. 2, Ch. 53, Shloka 4 & 13",
    )
    _add_rule(
        "VYA-14",
        a12_6_8_malefic_risk,
        "Pada (AL & A12)",
        "Vyaya Pada (A12 / UL) in 6th/8th from Arudha Lagna (AL) + Malefics",
        "Public financial loss, status decline, or forced relocation away from home.",
        f"AL={SIGN_NAMES[al_sign]}, A12={SIGN_NAMES[a12_sign]} ({a12_house_from_al}H from AL), Malefics={a12_inf['malefics']}",
        "Vol. 1, Ch. 29 & Ch. 30",
    )
    _add_rule(
        "VYA-15",
        a12_2nd_protected,
        "Pada (2nd from A12)",
        "Benefics occupying/aspecting 2nd from Vyaya Pada (A12 / UL)",
        "Protects financial reserves and sustains family despite high 12th outflows.",
        f"2nd from A12={SIGN_NAMES[a12_2nd_sign]} | Benefics={a12_2nd_inf['benefics']}",
        "Vol. 1, Ch. 30",
    )
    _add_rule(
        "VYA-16",
        ad_in_dusthana_from_md_malefic,
        "Vimshottari Dasha",
        "Antardasha Lord in 6th/8th/12th from Mahadasha Lord + Malefics",
        "Triggers Videsha Gamana (foreign travel), displacement, or expenses.",
        f"Active MD/AD={md or '-'}/{ad or '-'}, AD_from_MD={ad_from_md or 'N/A'}",
        "Vol. 2, Ch. 54.13, 55.29, 58.26",
        status_override=("TRIGGERED" if ad_in_dusthana_from_md_malefic else ("STANDBY" if not (md and ad) else "NOT_TRIGGERED")),
    )
    _add_rule(
        "VYA-17",
        sun_md_mars_rahu_confinement,
        "Vimshottari Dasha",
        "Sun MD / Mars or Rahu AD (with Bhukti lord in 8/12 from Sun)",
        "Karagriha Pravesha: High risk of confinement, state penalty, or isolation.",
        f"Active MD/AD={md or '-'}/{ad or '-'}, AD_from_Sun={ad_from_md or 'N/A'}",
        "Vol. 2, Ch. 54, Shloka 20 & 27",
        status_override=("TRIGGERED" if sun_md_mars_rahu_confinement else ("STANDBY" if not (md and ad) else "NOT_TRIGGERED")),
    )
    _add_rule(
        "VYA-18",
        bool(h12_lord_retro or retro_12h_benefics),
        "Vimshottari Dasha",
        "Retrograde 12th Lord or Benefic in 12th resumes Direct Motion",
        "Delayed foreign relocation or spiritual retreat materializes post-retrogression.",
        f"12L {h12_lord} retro={h12_lord_retro}, 12H retro benefics={retro_12h_benefics or 'None'}",
        "Vol. 2, Ch. 53, Shloka 15-16",
    )
    _add_rule(
        "VYA-19",
        bool(chara_dhanakshaya_signs),
        "Chara Dasha (Rashi)",
        "Chara Dasha of Rashi with Dasha Lord placed in 12th from it",
        "Dhanakshaya: Period of major financial outflow, investment, or loss.",
        f"Dhanakshaya Rashis: {[SIGN_NAMES[s] for s in chara_dhanakshaya_signs] or 'None'}",
        "Vol. 2, Ch. 52, Shloka 58",
    )
    _add_rule(
        "VYA-20",
        bool(chara_videsha_signs),
        "Chara Dasha (Rashi)",
        "Chara Dasha of Rashi trined/occupied by 12th Lord or Rahu/Ketu",
        "Videsha Bhramana: Long-distance travel, wandering, or foreign stay.",
        f"Videsha Rashis: {[SIGN_NAMES[s] for s in chara_videsha_signs[:6]]}",
        "Vol. 2, Ch. 52, Shloka 59-60",
    )
    _add_rule(
        "VYA-21",
        kalachakra_dirgha_yatra_active,
        "Kalachakra Dasha",
        "Kalachakra Dasha of Pisces Navamsa (within Leo/Aquarius Mahadasha)",
        "Dirgha Yatra: Extended foreign journey or distant relocation.",
        f"Moon D9={SIGN_NAMES.get(moon_d9_sign, 'N/A')}, D9 Lagna={SIGN_NAMES.get(d9_lagna_sign, 'N/A')}",
        "Vol. 2, Ch. 51, Shloka 17 & 31",
    )
    _add_rule(
        "VYA-22",
        sav_chronic_drain,
        "Ashtakavarga (SAV)",
        "Sarvashtakavarga (SAV) Bindus in 12th > SAV Bindus in 11th",
        "Chronic financial drain; expenses consistently outpace income.",
        f"12H SAV={sav_12}, 11H SAV={sav_11}",
        "Vol. 1, Ch. 66-72 (SAV)",
    )
    _add_rule(
        "VYA-23",
        sav_optimal_balance,
        "Ashtakavarga (SAV)",
        "Sarvashtakavarga (SAV) Bindus in 11th > 12th > 1st (Lagna)",
        "Optimal wealth accumulation paired with auspicious, controlled expenditure.",
        f"11H SAV={sav_11} > 12H SAV={sav_12} > 1H SAV={sav_1}",
        "Vol. 1, Ch. 66-72 (SAV)",
    )
    _add_rule(
        "VYA-24",
        venus_bav_12 is not None and venus_bav_12 >= 5,
        "Ashtakavarga (BAV)",
        "Venus BAV >= 5 Bindus in 12th House",
        "High bed comforts (Shayana Sukha), restorative sleep, and luxury gains.",
        f"Venus BAV in 12H={venus_bav_12 if venus_bav_12 is not None else 'N/A'}",
        "Vol. 1, Ch. 66-72 (Venus BAV)",
    )
    _add_rule(
        "VYA-25",
        double_transit_12h,
        "Gochara + Ashtakavarga",
        "Jupiter & Saturn Double Transit over 12th House/Lord in Key Kakshya",
        "Pinpoints exact month of foreign departure (bindu+) or hospital/loss (bindu-).",
        double_transit_details,
        "Vol. 1, Ch. 72 (Kakshya)",
        status_override=("TRIGGERED" if double_transit_12h else ("STANDBY" if not transits else "NOT_TRIGGERED")),
    )

    # =========================================================================
    # WEIGHTED 12TH HOUSE CONSTRUCTIVE BALANCE SCORE & MACRO VERDICT
    # =========================================================================
    score = 60
    if expenditure_profile.startswith("Constructive"):
        score += 10
    elif expenditure_profile.startswith("Loss"):
        score -= 10
    if ven_in_12h_strong:
        score += 10
    if vry_pure_vimala:
        score += 8
    if vry_afflicted:
        score -= 8
    if moksha_yoga_active:
        score += 8
    if vargottama_12_factors:
        score += 6
    if h12_lord_neecha_or_krura_d9:
        score -= 10
    if a12_2nd_protected:
        score += 6
    if a12_6_8_malefic_risk:
        score -= 8
    if bandhana_yoga_active:
        score -= 12
    if bhanga_reasons:
        score += 8
    if sav_optimal_balance:
        score += 8
    elif sav_chronic_drain:
        score -= 10
    score = max(10, min(98, score))

    if moksha_yoga_active and score >= 70:
        macro_verdict = "Dharmic Release, Foreign Prosperity & Spiritual Elevation"
    elif videsha_yoga_active and score >= 60:
        macro_verdict = "Constructive Foreign Settlement & Controlled Outflow"
    elif bandhana_yoga_active or sav_chronic_drain or score < 48:
        macro_verdict = "High Drain / Confinement Caution — Proactive Pacing & Shanti Advised"
    else:
        macro_verdict = "Balanced Expenditure, Restorative Sleep & Moderate Foreign Potential"

    triggered_rules = [r for r in rules if r["triggered"]]

    return {
        "status": "ok",
        "source_text": "Brihat Parashara Hora Shastra (Vol. 1 & 2, Dr. Suresh Chandra Mishra Ed.)",
        "summary": {
            "macro_verdict": macro_verdict,
            "vyaya_balance_score": score,
            "expenditure_profile": expenditure_profile,
            "videsha_foreign_active": videsha_yoga_active,
            "moksha_spiritual_active": moksha_yoga_active,
            "vipareeta_raja_yoga": "Pure Vimala Active" if vry_pure_vimala else ("Afflicted Caution" if vry_afflicted else "Inactive"),
            "bandhana_caution": bandhana_yoga_active,
            "rules_audited": len(rules),
            "rules_triggered": len(triggered_rules),
        },
        "module_1_d1_vyaya": module_1_d1,
        "module_2_vargas_d9_d12": module_2_vargas,
        "module_3_padas_al_a12": module_3_padas,
        "module_4_timing": module_4_timing,
        "module_5_yogas_bhanga": module_5_yogas,
        "module_6_av_gochara": module_6_av_gochara,
        "module_7_rules": rules,
        "triggered_rules": triggered_rules,
    }
