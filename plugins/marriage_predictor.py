#!/usr/bin/env python3
"""
plugins/marriage_predictor.py
Complete Brihat Parashara Hora Shastra (BPHS Vol. 1 & 2, Dr. Suresh Chandra Mishra Ed.)
Macro Marriage (Vivaha), Spouse, Timing, Longevity & 25-Rule Algorithmic Engine (VIV-01..VIV-25).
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

# Classical Pushkara Navamsa Pada indices (1-based padas of 3°20' within each sign)
# Fire (1,5,9): 7th & 9th pada; Earth (2,6,10): 3rd & 5th; Air (3,7,11): 6th & 8th; Water (4,8,12): 1st & 3rd
PUSHKARA_PADA_BY_ELEMENT: Dict[int, Set[int]] = {
    1: {7, 9}, 5: {7, 9}, 9: {7, 9},
    2: {3, 5}, 6: {3, 5}, 10: {3, 5},
    3: {6, 8}, 7: {6, 8}, 11: {6, 8},
    4: {1, 3}, 8: {1, 3}, 12: {1, 3},
}

SEVENTH_LORD_IN_HOUSE: Dict[int, str] = {
    1: "Marries someone known from childhood or connected family; spouse is stable, virtuous, and independently wealthy (watch fickle mind/Vata if afflicted).",
    2: "Wealth gain and family expansion via spouse; if malefic/afflicted, indicates delayed or multiple marriages (2nd is Maraka & Kutumba).",
    3: "Good fortune for siblings and spouse linked to siblings/neighbors; progeny/marital bliss requires benefic aspect.",
    4: "Truthful, religious, devoted spouse; brings conveyances, property, and domestic happiness (malefic pressure disturbs peace).",
    5: "Spouse from noble, wealthy, honorable lineage; strong dharma, virtuous progeny, and romantic attachment.",
    6: "Spouse may be sickly, hostile, or estranged; danger of conflict/extramarital friction unless mitigated by benefic aspects.",
    7: "Handsome/beautiful, virtuous, wealthy, high-character spouse; deep mutual attachment, courage, and stability.",
    8: "Risk of separation, chronic health issues for spouse, or longevity strain unless protected by strong benefic aspects.",
    9: "Virtuous, righteous spouse triggering rise in fortune (Bhagyodaya) after marriage; dharma and long-distance travel together.",
    10: "Ambitious, career-oriented spouse elevating public status and authority; success in commerce and profession.",
    11: "High material prosperity, wealth gains, and fulfillment of desires via spouse; strong indicator of multiple alliances if afflicted.",
    12: "Heavy expenditure on spouse, foreign/distant settlement with partner, or loss of bed pleasures/separation if weak or afflicted.",
}

PLANET_IN_7H_EFFECTS: Dict[str, str] = {
    "Sun": "Proud, authoritative, or government-linked spouse; watch marital ego clashes or delayed union.",
    "Moon": "Attractive, emotionally responsive spouse; waxing Moon grants harmony, waning Moon needs emotional grounding.",
    "Mars": "Passionate, assertive, or quarrelsome spouse; Kuja Dosha active unless Bhanga applies.",
    "Mercury": "Intelligent, articulate, youthful, and commercially astute spouse (evaluate for malefic association).",
    "Jupiter": "Learned, noble, dharmic, and loyal spouse; strong protective grace for marriage.",
    "Venus": "Beautiful, charming spouse and strong conjugal pleasure (requires stabilizing influence to curb over-indulgence).",
    "Saturn": "Older, mature, serious, or ascetic-minded spouse; notable delay in marriage but durable if dignified.",
    "Rahu": "Unconventional, foreign, inter-caste, or cross-cultural union; avoid illusion/deceit if heavily afflicted.",
    "Ketu": "Karmic, spiritual, or detached marital dynamic; requires conscious communication to prevent dissatisfaction.",
}

# Explicit BPHS Vol. 2 (Ch. 54–60) Mahadasha / Antardasha Vivaha Trigger Matrix
BPHS_VIVAHA_MD_AD: Dict[Tuple[str, str], Dict[str, str]] = {
    ("Sun", "Moon"): {"ref": "Vol. 2, Ch. 54 (Shloka 4, 12)", "sutra": "Vivaham shubhakaryam cha (Moon in Kendra/Trikona or 4/7/9/10/11 from Sun)."},
    ("Sun", "Jupiter"): {"ref": "Vol. 2, Ch. 54 (Shloka 32)", "sutra": "Vivaham rajadarshanam (Jupiter in Kendra/Trikona/Own/Exalted)."},
    ("Sun", "Saturn"): {"ref": "Vol. 2, Ch. 54 (Shloka 40-42)", "sutra": "Vivahadi sukaryam cha grihe (Saturn in 11th/Kendra/Trikona/Own/Exalted)."},
    ("Sun", "Mercury"): {"ref": "Vol. 2, Ch. 54 (Shloka 51)", "sutra": "Vivahah putrasambhavah (Mercury in 5/9/10 or strong)."},
    ("Sun", "Venus"): {"ref": "Vol. 2, Ch. 54 (Shloka 65)", "sutra": "Vivaho maunjibandhanam (Venus well-placed in Kendra/Trikona/11th)."},
    ("Moon", "Jupiter"): {"ref": "Vol. 2, Ch. 55 (Shloka 28)", "sutra": "Yajnavratavivahadi (Jupiter in Kendra/Trikona/3/11 from Moon)."},
    ("Moon", "Mercury"): {"ref": "Vol. 2, Ch. 55 (Shloka 42)", "sutra": "Vivaho yajnadiksha cha (Mercury in Kendra/Trikona/2/11 from Moon)."},
    ("Moon", "Venus"): {"ref": "Vol. 2, Ch. 55 (Shloka 53)", "sutra": "Ramya-stryarogya-sampadam (Venus strong in Kendra/Trikona/11th)."},
    ("Mars", "Rahu"): {"ref": "Vol. 2, Ch. 56 (Shloka 9)", "sutra": "Kalatra putralabhah syat (Rahu connected to Kendra/Trikona/Yogakaraka)."},
    ("Mars", "Moon"): {"ref": "Vol. 2, Ch. 56 (Shloka 70)", "sutra": "Vivahotsavakarmani (Moon in Kendra/Own/Exalted)."},
    ("Rahu", "Saturn"): {"ref": "Vol. 2, Ch. 57 (Shloka 22)", "sutra": "Vivahotsavakarmani (Saturn in Kendra/Trikona/11th/Own/Exalted)."},
    ("Rahu", "Mercury"): {"ref": "Vol. 2, Ch. 57 (Shloka 32)", "sutra": "Vivahotsavakarmani (Mercury in Kendra/Trikona/11th/Own/Exalted)."},
    ("Rahu", "Venus"): {"ref": "Vol. 2, Ch. 57 (Shloka 50)", "sutra": "Vivahotsavakarmani (Venus in Kendra/Trikona/11th/Own/Exalted)."},
    ("Jupiter", "Mars"): {"ref": "Vol. 2, Ch. 58 (Shloka 65)", "sutra": "Vidyavivahakaryani (Mars in Kendra/Trikona/Own/Exalted)."},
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
    """Classical Jaimini / BPHS Rashi Drishti (sign aspects)."""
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
    """BPHS Vol. 1 Ch. 29 Arudha Pada with exact 1st/7th house Parashari exception rule."""
    dist = (lord_sign - base_sign) % 12
    raw_pada = ((lord_sign - 1 + dist) % 12) + 1
    rel_house = _house_from(raw_pada, base_sign)
    if rel_house in (1, 7):
        return _sign_offset(raw_pada, 10)
    return raw_pada


def _drekkana_lord(sign: int, deg_in_sign: float) -> str:
    if deg_in_sign < 10.0:
        d_sign = sign
    elif deg_in_sign < 20.0:
        d_sign = _sign_offset(sign, 5)
    else:
        d_sign = _sign_offset(sign, 9)
    return SIGN_LORDS.get(d_sign, "")


def _is_pushkara_navamsa(sign: int, deg_in_sign: float) -> bool:
    pada = min(9, int(deg_in_sign // (30.0 / 9.0)) + 1)
    return pada in PUSHKARA_PADA_BY_ELEMENT.get(sign, set())


def _navamsa_gana_type(deg_in_sign: float) -> str:
    pada = min(9, int(deg_in_sign // (30.0 / 9.0)) + 1)
    # Classical 3-fold Navamsa quality classification (Deva / Manushya / Krura-Rakshasa cycle)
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

    # Mercury acts as benefic unless conjoined solely with malefics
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


def _extract_active_dasha(packet: Dict[str, Any]) -> Dict[str, Any]:
    """Fault-tolerantly read current/upcoming Vimshottari MD/AD from packet['dasha']."""
    dasha = packet.get("dasha") or {}
    md_lord = ""
    ad_lord = ""
    upcoming: List[Dict[str, Any]] = []

    if isinstance(dasha, dict):
        cur = dasha.get("current") or dasha.get("active") or dasha.get("current_dasha") or {}
        if isinstance(cur, dict):
            md_lord = str(cur.get("mahadasha") or cur.get("md") or cur.get("lord") or "")
            ad_lord = str(cur.get("antardasha") or cur.get("ad") or cur.get("bhukti") or "")
        if not md_lord and isinstance(dasha.get("mahadasha"), str):
            md_lord = dasha["mahadasha"]
        if not ad_lord and isinstance(dasha.get("antardasha"), str):
            ad_lord = dasha["antardasha"]
        # Check vimshottari sub-dict
        vim = dasha.get("vimshottari")
        if isinstance(vim, dict):
            vcur = vim.get("current") or vim.get("active") or {}
            if isinstance(vcur, dict):
                md_lord = md_lord or str(vcur.get("mahadasha") or vcur.get("md") or vcur.get("lord") or "")
                ad_lord = ad_lord or str(vcur.get("antardasha") or vcur.get("ad") or vcur.get("bhukti") or "")
            periods = vim.get("periods") or vim.get("timeline") or []
            if isinstance(periods, list):
                upcoming = periods[:12]
        elif isinstance(dasha.get("periods"), list):
            upcoming = dasha["periods"][:12]

    return {
        "mahadasha": md_lord.strip().title() if md_lord else "",
        "antardasha": ad_lord.strip().title() if ad_lord else "",
        "timeline_sample": upcoming,
    }


def _extract_transit_positions(packet: Dict[str, Any]) -> Dict[str, Dict[str, Any]]:
    """Read live transit (Gochara) planetary sign/longitude if present in packet plugins or extra."""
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

    d9: Dict[str, int] = (packet.get("vargas") or {}).get("D9") or packet.get("D9") or {}
    sav_map = packet.get("SAV") or {}
    bav_map = packet.get("BAV") or {}
    birth_meta = packet.get("birth_meta") or {}
    extra = packet.get("extra") or {}
    gender = str(birth_meta.get("gender") or extra.get("gender") or "unspecified").strip().lower()

    lagna_sign = int((d1.get("Lagna") or {}).get("sign_num") or 0)
    if not (1 <= lagna_sign <= 12):
        return {"status": "standby", "reason": "Invalid Lagna sign in D1."}

    benefics, malefics, waxing_moon = _extract_natural_benefics_malefics(d1)

    # Planet sign lookup in D1
    p_sign: Dict[str, int] = {}
    p_house: Dict[str, int] = {}
    p_deg: Dict[str, float] = {}
    p_lon: Dict[str, float] = {}
    for p in NINE_PLANETS:
        info = d1.get(p) or {}
        s = int(info.get("sign_num") or 0)
        if 1 <= s <= 12:
            p_sign[p] = s
            p_house[p] = _house_from(s, lagna_sign)
            p_deg[p] = float(info.get("degree_in_sign") or (float(info.get("longitude", 0.0)) % 30.0))
            p_lon[p] = float(info.get("longitude") or ((s - 1) * 30.0 + p_deg[p]))

    lagna_lon = float((d1.get("Lagna") or {}).get("longitude") or ((lagna_sign - 1) * 30.0))

    # Core house signs & lords
    house_signs = {h: _sign_offset(lagna_sign, h) for h in range(1, 13)}
    house_lords = {h: SIGN_LORDS[house_signs[h]] for h in range(1, 13)}

    h1_lord = house_lords[1]
    h2_lord = house_lords[2]
    h5_lord = house_lords[5]
    h7_sign = house_signs[7]
    h7_lord = house_lords[7]
    h8_sign = house_signs[8]
    h8_lord = house_lords[8]
    h11_lord = house_lords[11]
    h12_sign = house_signs[12]
    h12_lord = house_lords[12]

    h7_lord_sign = p_sign.get(h7_lord, 0)
    h7_lord_house = p_house.get(h7_lord, 0)
    h7_lord_info = d1.get(h7_lord) or {}
    h7_lord_retro = bool(h7_lord_info.get("retrograde", False))
    h7_lord_combust = bool(h7_lord_info.get("combust", False))
    h7_lord_dignity = _dignity_label(h7_lord, h7_lord_sign) if h7_lord_sign else "Unknown"

    ven_sign = p_sign.get("Venus", 0)
    ven_house = p_house.get("Venus", 0)
    ven_info = d1.get("Venus") or {}
    ven_retro = bool(ven_info.get("retrograde", False))
    ven_combust = bool(ven_info.get("combust", False))
    ven_dignity = _dignity_label("Venus", ven_sign) if ven_sign else "Unknown"

    jup_sign = p_sign.get("Jupiter", 0)
    jup_house = p_house.get("Jupiter", 0)
    mars_sign = p_sign.get("Mars", 0)
    mars_house = p_house.get("Mars", 0)
    sat_sign = p_sign.get("Saturn", 0)
    sat_house = p_house.get("Saturn", 0)
    moon_sign = p_sign.get("Moon", 0)
    rahu_sign = p_sign.get("Rahu", 0)
    ketu_sign = p_sign.get("Ketu", 0)

    # Occupants & Graha aspects by sign
    occupants_by_sign: Dict[int, List[str]] = {s: [] for s in range(1, 13)}
    aspects_by_sign: Dict[int, List[str]] = {s: [] for s in range(1, 13)}
    for p, s in p_sign.items():
        occupants_by_sign[s].append(p)
        for asp_s in _graha_aspected_signs(p, s):
            aspects_by_sign[asp_s].append(p)

    h7_occupants = occupants_by_sign.get(h7_sign, [])
    h7_aspects = aspects_by_sign.get(h7_sign, [])
    h7_benefics = [p for p in h7_occupants if p in benefics]
    h7_malefics = [p for p in h7_occupants if p in malefics]
    h7_benefic_aspects = [p for p in h7_aspects if p in benefics]
    h7_malefic_aspects = [p for p in h7_aspects if p in malefics]

    h7_lord_benefic_aspects = [p for p in aspects_by_sign.get(h7_lord_sign, []) if p in benefics and p != h7_lord]
    h7_lord_malefic_aspects = [p for p in aspects_by_sign.get(h7_lord_sign, []) if p in malefics and p != h7_lord]
    h7_lord_conj_benefics = [p for p in occupants_by_sign.get(h7_lord_sign, []) if p in benefics and p != h7_lord]
    h7_lord_conj_malefics = [p for p in occupants_by_sign.get(h7_lord_sign, []) if p in malefics and p != h7_lord]
    h7_lord_has_benefic_support = bool(h7_lord_benefic_aspects or h7_lord_conj_benefics)
    h7_lord_afflicted = bool(h7_lord_malefic_aspects or h7_lord_conj_malefics or h7_lord_combust or _is_debilitated(h7_lord, h7_lord_sign))

    # 2nd & 11th house links with 7th lord
    h2_sign = house_signs[2]
    h11_sign = house_signs[11]
    link_2_7_11: List[str] = []
    if h7_lord_house in (2, 11):
        link_2_7_11.append(f"7L {h7_lord} placed in {h7_lord_house}H")
    if p_house.get(h2_lord) == 7:
        link_2_7_11.append(f"2L {h2_lord} placed in 7H")
    if p_house.get(h11_lord) == 7:
        link_2_7_11.append(f"11L {h11_lord} placed in 7H")
    if p_sign.get(h2_lord) == h7_lord_sign and h2_lord != h7_lord:
        link_2_7_11.append(f"2L {h2_lord} conjoins 7L {h7_lord}")
    if p_sign.get(h11_lord) == h7_lord_sign and h11_lord != h7_lord:
        link_2_7_11.append(f"11L {h11_lord} conjoins 7L {h7_lord}")

    # 8th House (Mangalya Sthana — Vol. 2 Ch. 83)
    h8_occupants = occupants_by_sign.get(h8_sign, [])
    h8_benefics = [p for p in h8_occupants if p in benefics]
    h8_malefics = [p for p in h8_occupants if p in malefics]
    h8_lord_house = p_house.get(h8_lord, 0)
    h8_lord_strong = h8_lord_house in (1, 4, 5, 7, 9, 10) and not _is_debilitated(h8_lord, p_sign.get(h8_lord, 0))

    module_1_d1 = {
        "seventh_house_sign": SIGN_NAMES[h7_sign],
        "seventh_lord": h7_lord,
        "seventh_lord_house": h7_lord_house,
        "seventh_lord_sign": SIGN_NAMES.get(h7_lord_sign, ""),
        "seventh_lord_dignity": h7_lord_dignity,
        "seventh_lord_retrograde": h7_lord_retro,
        "seventh_lord_combust": h7_lord_combust,
        "seventh_lord_phala": SEVENTH_LORD_IN_HOUSE.get(h7_lord_house, ""),
        "seventh_house_occupants": h7_occupants,
        "seventh_house_occupant_effects": {p: PLANET_IN_7H_EFFECTS.get(p, "") for p in h7_occupants},
        "seventh_house_aspects": h7_aspects,
        "benefic_influences_on_7h": sorted(set(h7_benefics + h7_benefic_aspects)),
        "malefic_influences_on_7h": sorted(set(h7_malefics + h7_malefic_aspects)),
        "kalatrakaraka_venus": {
            "sign": SIGN_NAMES.get(ven_sign, ""),
            "house": ven_house,
            "dignity": ven_dignity,
            "retrograde": ven_retro,
            "combust": ven_combust,
            "strong_placement": ven_house in (1, 2, 4, 5, 7, 9, 10, 11) and not ven_combust and not _is_debilitated("Venus", ven_sign),
        },
        "stri_jataka_indicators": {
            "gender_context": gender,
            "jupiter_house": jup_house,
            "jupiter_dignity": _dignity_label("Jupiter", jup_sign) if jup_sign else "Unknown",
            "eighth_house_mangalya_sign": SIGN_NAMES[h8_sign],
            "eighth_house_benefics": h8_benefics,
            "eighth_house_malefics": h8_malefics,
            "eighth_lord_strong_in_kendra_trikona": h8_lord_strong,
        },
        "family_expansion_2_11_links": link_2_7_11,
        "waxing_moon": waxing_moon,
        "retrogression_dasha_note": (
            "Retrograde 7L/Venus intensifies desire and delays finalization; BPHS Vol. 2 Ch. 53 (15-16) states full auspicious results mature upon resuming direct motion."
            if (h7_lord_retro or ven_retro)
            else "No retrogression delay on primary marriage significators."
        ),
    }

    # =========================================================================
    # MODULE 2: NAVAMSA (D9) & DIVISIONAL SYNTHESIS (BPHS Vol. 1 Ch. 6-7, Vol. 2 Ch. 53, 59)
    # =========================================================================
    d9_lagna_sign = int(d9.get("Lagna") or d9.get("Asc") or 0)
    d9_h7_sign = _sign_offset(d9_lagna_sign, 7) if 1 <= d9_lagna_sign <= 12 else 0
    d9_h7_lord = SIGN_LORDS.get(d9_h7_sign, "") if d9_h7_sign else ""

    d9_occupants_by_sign: Dict[int, List[str]] = {s: [] for s in range(1, 13)}
    d9_aspects_by_sign: Dict[int, List[str]] = {s: [] for s in range(1, 13)}
    for p in NINE_PLANETS:
        ds = int(d9.get(p) or 0)
        if 1 <= ds <= 12:
            d9_occupants_by_sign[ds].append(p)
            for asp_s in _graha_aspected_signs(p, ds):
                d9_aspects_by_sign[asp_s].append(p)

    d9_lagna_occ = d9_occupants_by_sign.get(d9_lagna_sign, []) if d9_lagna_sign else []
    d9_h7_occ = d9_occupants_by_sign.get(d9_h7_sign, []) if d9_h7_sign else []

    h7_lord_d9_sign = int(d9.get(h7_lord) or 0)
    ven_d9_sign = int(d9.get("Venus") or 0)
    h7_lord_d9_dignity = _dignity_label(h7_lord, h7_lord_d9_sign) if h7_lord_d9_sign else "Unknown"
    ven_d9_dignity = _dignity_label("Venus", ven_d9_sign) if ven_d9_sign else "Unknown"

    vargottama_factors: List[str] = []
    if d9_lagna_sign and d9_lagna_sign == lagna_sign:
        vargottama_factors.append("Lagna")
    if d9_h7_sign and d9_h7_sign == h7_sign:
        vargottama_factors.append("7th House")
    if h7_lord_d9_sign and h7_lord_d9_sign == h7_lord_sign:
        vargottama_factors.append(f"7L {h7_lord}")
    if ven_d9_sign and ven_d9_sign == ven_sign:
        vargottama_factors.append("Venus")
    if jup_sign and int(d9.get("Jupiter") or 0) == jup_sign:
        vargottama_factors.append("Jupiter")

    neecha_navamsa_flags: List[str] = []
    if h7_lord_d9_sign and _is_debilitated(h7_lord, h7_lord_d9_sign):
        neecha_navamsa_flags.append(f"D1 7L {h7_lord} in Neecha Navamsa ({SIGN_NAMES[h7_lord_d9_sign]})")
    if ven_d9_sign and _is_debilitated("Venus", ven_d9_sign):
        neecha_navamsa_flags.append(f"Venus in Neecha Navamsa ({SIGN_NAMES[ven_d9_sign]})")

    pushkara_flags: List[str] = []
    if h7_lord_sign and _is_pushkara_navamsa(h7_lord_sign, p_deg.get(h7_lord, 0.0)):
        pushkara_flags.append(f"7L {h7_lord} in Pushkara Navamsa")
    if ven_sign and _is_pushkara_navamsa(ven_sign, p_deg.get("Venus", 0.0)):
        pushkara_flags.append("Venus in Pushkara Navamsa")

    d1_7l_d9_7l_relation: List[str] = []
    if d9_h7_lord:
        if d9_h7_lord == h7_lord:
            d1_7l_d9_7l_relation.append(f"Same planet ({h7_lord}) rules both D1 7H and D9 7H")
        else:
            s_d1_7l = p_sign.get(h7_lord, 0)
            s_d9_7l = p_sign.get(d9_h7_lord, 0)
            if s_d1_7l and s_d9_7l:
                if s_d1_7l == s_d9_7l:
                    d1_7l_d9_7l_relation.append(f"D1 7L {h7_lord} & D9 7L {d9_h7_lord} conjoined in D1 ({SIGN_NAMES[s_d1_7l]})")
                if s_d9_7l in _graha_aspected_signs(h7_lord, s_d1_7l) and s_d1_7l in _graha_aspected_signs(d9_h7_lord, s_d9_7l):
                    d1_7l_d9_7l_relation.append(f"Mutual aspect in D1 between D1 7L {h7_lord} & D9 7L {d9_h7_lord}")
                if SIGN_LORDS.get(s_d1_7l) == d9_h7_lord and SIGN_LORDS.get(s_d9_7l) == h7_lord:
                    d1_7l_d9_7l_relation.append(f"Parivartana (Mutual Exchange) in D1 between {h7_lord} & {d9_h7_lord}")
            ds_1 = int(d9.get(h7_lord) or 0)
            ds_2 = int(d9.get(d9_h7_lord) or 0)
            if ds_1 and ds_2:
                if ds_1 == ds_2:
                    d1_7l_d9_7l_relation.append(f"Conjoined in D9 ({SIGN_NAMES[ds_1]})")
                elif ds_2 in _graha_aspected_signs(h7_lord, ds_1) and ds_1 in _graha_aspected_signs(d9_h7_lord, ds_2):
                    d1_7l_d9_7l_relation.append(f"Mutual aspect in D9 between {h7_lord} & {d9_h7_lord}")

    d9_dusthana_malefics: List[str] = []
    if d9_lagna_sign:
        for p in malefics:
            ds = int(d9.get(p) or 0)
            if ds and _house_from(ds, d9_lagna_sign) in (6, 8, 12):
                d9_dusthana_malefics.append(f"{p} in D9 {_house_from(ds, d9_lagna_sign)}H")

    module_2_d9 = {
        "d9_lagna_sign": SIGN_NAMES.get(d9_lagna_sign, ""),
        "d9_seventh_sign": SIGN_NAMES.get(d9_h7_sign, ""),
        "d9_seventh_lord": d9_h7_lord,
        "d9_lagna_occupants": d9_lagna_occ,
        "d9_seventh_occupants": d9_h7_occ,
        "d1_7l_in_d9": {"sign": SIGN_NAMES.get(h7_lord_d9_sign, ""), "dignity": h7_lord_d9_dignity, "navamsa_gana": _navamsa_gana_type(p_deg.get(h7_lord, 0.0))},
        "venus_in_d9": {"sign": SIGN_NAMES.get(ven_d9_sign, ""), "dignity": ven_d9_dignity, "navamsa_gana": _navamsa_gana_type(p_deg.get("Venus", 0.0))},
        "vargottama_factors": vargottama_factors,
        "neecha_navamsa_flags": neecha_navamsa_flags,
        "pushkara_navamsa_flags": pushkara_flags,
        "d1_7l_d9_7l_relationship": d1_7l_d9_7l_relation,
        "d9_dusthana_malefics": d9_dusthana_malefics,
    }

    # =========================================================================
    # MODULE 3: UPAPADA LAGNA (UL / A12) & DARAPADA (A7) (BPHS Vol. 1 Ch. 29-30)
    # =========================================================================
    a7_sign = _compute_arudha_pada(h7_sign, p_sign.get(h7_lord, h7_sign))
    ul_sign = _compute_arudha_pada(h12_sign, p_sign.get(h12_lord, h12_sign))
    ul_lord = SIGN_LORDS[ul_sign]
    ul_2_sign = _sign_offset(ul_sign, 2)
    ul_2_lord = SIGN_LORDS[ul_2_sign]
    ul_7_sign = _sign_offset(ul_sign, 7)
    ul_8_sign = _sign_offset(ul_sign, 8)

    def _sign_influences(target_sign: int) -> Dict[str, List[str]]:
        occ = occupants_by_sign.get(target_sign, [])
        graha_asp = aspects_by_sign.get(target_sign, [])
        rashi_asp_signs = _rashi_aspected_signs(target_sign)
        rashi_asp = [p for s in rashi_asp_signs for p in occupants_by_sign.get(s, [])]
        all_inf = sorted(set(occ + graha_asp + rashi_asp))
        return {
            "occupants": occ,
            "graha_aspects": graha_asp,
            "rashi_aspects": sorted(set(rashi_asp)),
            "benefics": [p for p in all_inf if p in benefics],
            "malefics": [p for p in all_inf if p in malefics],
            "exalted_occupants": [p for p in occ if EXALTATION_SIGNS.get(p) == target_sign],
            "debilitated_occupants": [p for p in occ if DEBILITATION_SIGNS.get(p) == target_sign],
        }

    ul_inf = _sign_influences(ul_sign)
    ul2_inf = _sign_influences(ul_2_sign)
    ul7_inf = _sign_influences(ul_7_sign)
    ul8_inf = _sign_influences(ul_8_sign)

    ul2_malefics_occ = [p for p in ul2_inf["occupants"] if p in ("Rahu", "Ketu", "Saturn", "Mars")]
    ul2_malefic_dignified = bool(ul2_malefics_occ) and all(_is_dignified(p, ul_2_sign) for p in ul2_malefics_occ)
    ul2_has_benefic_relief = bool(ul2_inf["benefics"])
    ul2_lord_sign = p_sign.get(ul_2_lord, 0)
    ul2_lord_house_from_ul = _house_from(ul2_lord_sign, ul_sign) if ul2_lord_sign else 0
    ul2_lord_weak = (
        (ul2_lord_house_from_ul in (6, 8, 12))
        or (ul2_lord_sign and _is_debilitated(ul_2_lord, ul2_lord_sign))
    )
    ul2_severe_affliction = (bool(ul2_malefics_occ) or bool(ul2_lord_weak)) and not ul2_has_benefic_relief and not ul2_malefic_dignified
    ul8_benefic_second_marriage = ul2_severe_affliction and bool(ul8_inf["benefics"])
    ul8_malefic_longevity_risk = bool([p for p in ul8_inf["occupants"] if p in malefics]) and not bool(ul8_inf["benefics"])

    module_3_ul = {
        "upapada_lagna_sign": SIGN_NAMES[ul_sign],
        "upapada_lagna_house_from_d1": _house_from(ul_sign, lagna_sign),
        "upapada_lord": ul_lord,
        "darapada_a7_sign": SIGN_NAMES[a7_sign],
        "darapada_a7_house_from_d1": _house_from(a7_sign, lagna_sign),
        "ul_influences": ul_inf,
        "second_from_ul": {
            "sign": SIGN_NAMES[ul_2_sign],
            "lord": ul_2_lord,
            "lord_house_from_ul": ul2_lord_house_from_ul,
            "influences": ul2_inf,
            "malefic_dignity_exception": ul2_malefic_dignified,
            "benefic_relief_present": ul2_has_benefic_relief,
            "separation_risk_active": ul2_severe_affliction,
        },
        "seventh_from_ul": {"sign": SIGN_NAMES[ul_7_sign], "influences": ul7_inf},
        "eighth_from_ul": {
            "sign": SIGN_NAMES[ul_8_sign],
            "influences": ul8_inf,
            "second_marriage_benefic_support": ul8_benefic_second_marriage,
            "spouse_longevity_caution": ul8_malefic_longevity_risk,
        },
    }

    # =========================================================================
    # MODULE 4: TIMING OF MARRIAGE (VIMSHOTTARI, CHARA & KALACHAKRA DASHA — Vol. 2 Ch. 51-60)
    # =========================================================================
    dasha_info = _extract_active_dasha(packet)
    md = dasha_info["mahadasha"]
    ad = dasha_info["antardasha"]

    primary_triggers: List[str] = []
    for cand in [h7_lord, "Venus", ul_lord, d9_h7_lord] + h7_occupants:
        if cand and cand not in primary_triggers:
            primary_triggers.append(cand)
    if rahu_sign == h7_sign or rahu_sign == h7_lord_sign:
        if "Rahu" not in primary_triggers:
            primary_triggers.append("Rahu")
    if ketu_sign == h7_sign or ketu_sign == h7_lord_sign:
        if "Ketu" not in primary_triggers:
            primary_triggers.append("Ketu")

    maraka_lords = {h2_lord, h7_lord}
    active_md_ad_match = BPHS_VIVAHA_MD_AD.get((md, ad)) if (md and ad) else None

    venus_dasha_eligible = (ven_house in (1, 4, 5, 7, 9, 10, 11) or _is_dignified("Venus", ven_sign))
    h7l_dasha_eligible = (h7_lord_house in (1, 2, 4, 5, 7, 9, 10, 11) or _is_dignified(h7_lord, h7_lord_sign))

    # Chara Dasha marriage-activating signs (Vol. 2 Ch. 52 Shloka 65-66)
    darakaraka = str(((packet.get("chara_karakas") or {}).get("DK") or (packet.get("chara_karakas") or {}).get("Darakaraka") or ""))
    dk_sign = p_sign.get(darakaraka, 0) if darakaraka else 0
    chara_marriage_signs: Set[int] = {s for s in (h7_lord_sign, ul_sign, dk_sign, h7_sign) if 1 <= s <= 12}
    for s in range(1, 13):
        ben_in_567 = any(
            occupants_by_sign.get(_sign_offset(s, h), [])
            and any(p in benefics for p in occupants_by_sign.get(_sign_offset(s, h), []))
            for h in (5, 6, 7)
        )
        if ben_in_567 and _is_dignified(SIGN_LORDS[s], p_sign.get(SIGN_LORDS[s], 0)):
            chara_marriage_signs.add(s)

    # Paka & Bhoga Rashi dararti check (Vol. 2 Ch. 52 Shloka 14) on 7th house sign
    paka_7 = h7_lord_sign
    bhoga_7 = a7_sign
    dararti_flags: List[str] = []
    if paka_7:
        m7_paka = [p for p in occupants_by_sign.get(_sign_offset(paka_7, 7), []) if p in malefics]
        if m7_paka:
            dararti_flags.append(f"Malefics {m7_paka} in 7th from Paka Rashi ({SIGN_NAMES[paka_7]})")
    if bhoga_7:
        m7_bhoga = [p for p in occupants_by_sign.get(_sign_offset(bhoga_7, 7), []) if p in malefics]
        if m7_bhoga:
            dararti_flags.append(f"Malefics {m7_bhoga} in 7th from Bhoga Rashi ({SIGN_NAMES[bhoga_7]})")

    # Kalachakra Dasha signs (Vol. 2 Ch. 51 Shloka 4)
    kalachakra_marriage_signs = sorted({2, 7} | ({ven_sign} if ven_sign else set()))

    # Early vs. Delayed timing tendency
    delay_factors: List[str] = []
    early_factors: List[str] = []
    if sat_house == 7 or h7_sign in _graha_aspected_signs("Saturn", sat_sign):
        delay_factors.append("Saturn influences 7th House")
    if sat_sign == h7_lord_sign or h7_lord_sign in _graha_aspected_signs("Saturn", sat_sign):
        delay_factors.append(f"Saturn influences 7L {h7_lord}")
    if sat_sign == ven_sign or ven_sign in _graha_aspected_signs("Saturn", sat_sign):
        delay_factors.append("Saturn influences Venus")
    if rahu_sign in (h7_sign, h7_lord_sign, ven_sign):
        delay_factors.append("Rahu conjoins 7H/7L/Venus")
    if p_sign.get("Sun") in (h7_sign, h7_lord_sign) or ven_combust or h7_lord_combust:
        delay_factors.append("Solar heat/combustion on 7H/7L/Venus")
    if h7_lord_sign in FIXED_SIGNS and ("Saturn influences 7L" in " ".join(delay_factors)):
        delay_factors.append("7L in Fixed (Sthira) sign with Saturn influence")
    if h7_lord_retro or ven_retro:
        delay_factors.append("Retrograde 7L or Venus delays finalization until direct-motion trigger")

    if h7_lord_house in (1, 4, 5, 7, 9, 10) and h7_lord_has_benefic_support:
        early_factors.append("7L in Kendra/Trikona with benefic support")
    if ven_house in (1, 4, 5, 7, 9, 10) and not ven_combust:
        early_factors.append("Venus in Kendra/Trikona")
    if p_sign.get(h1_lord) in MOVABLE_SIGNS and h7_lord_sign in MOVABLE_SIGNS:
        early_factors.append("Lagna Lord & 7th Lord in Movable (Chara) signs")

    if len(delay_factors) >= 2:
        timing_tendency = "Delayed"
    elif len(early_factors) >= 2 and len(delay_factors) == 0:
        timing_tendency = "Early"
    else:
        timing_tendency = "Moderate"

    module_4_timing = {
        "primary_vimshottari_triggers": primary_triggers,
        "current_mahadasha": md or "Not supplied in packet",
        "current_antardasha": ad or "Not supplied in packet",
        "current_bphs_explicit_vivaha_combo": active_md_ad_match,
        "venus_dasha_vivaha_ready": venus_dasha_eligible,
        "seventh_lord_dasha_vivaha_ready": h7l_dasha_eligible,
        "maraka_health_caution_lords": sorted(maraka_lords),
        "chara_dasha_vivaha_signs": [SIGN_NAMES[s] for s in sorted(chara_marriage_signs)],
        "paka_bhoga_dararti_flags": dararti_flags,
        "kalachakra_vivaha_signs": [SIGN_NAMES[s] for s in kalachakra_marriage_signs],
        "timing_tendency": timing_tendency,
        "early_factors": early_factors,
        "delay_factors": delay_factors,
    }

    # =========================================================================
    # MODULE 5: CLASSICAL MARRIAGE YOGAS, DENIAL, DELAY & KUJA DOSHA BHANGA (Ch. 18, 82, 83)
    # =========================================================================
    # 5A. Early & Harmonious Yoga
    parivartana_1_7 = (p_house.get(h1_lord) == 7 and h7_lord_house == 1 and h1_lord != h7_lord)
    parivartana_5_7 = (p_house.get(h5_lord) == 7 and h7_lord_house == 5 and h5_lord != h7_lord)
    early_harmonious_yoga = (
        (h7_lord_house in (1, 4, 5, 7, 9, 10) and _is_dignified(h7_lord, h7_lord_sign) and h7_lord_has_benefic_support)
        or parivartana_1_7
        or parivartana_5_7
    )

    # 5B. Love / Unconventional Marriage Yoga
    h5_lord_sign = p_sign.get(h5_lord, 0)
    link_5_7 = (
        parivartana_5_7
        or (h5_lord_sign == h7_lord_sign and h5_lord != h7_lord)
        or (h5_lord_sign and h7_lord_sign in _graha_aspected_signs(h5_lord, h5_lord_sign))
        or (h7_lord_sign and h5_lord_sign in _graha_aspected_signs(h7_lord, h7_lord_sign))
        or (p_house.get(h5_lord) == 7 or h7_lord_house == 5)
    )
    rahu_5_7_link = (
        p_house.get("Rahu") in (5, 7)
        and (rahu_sign in (h7_sign, h7_lord_sign, ven_sign) or h7_lord_sign in _graha_aspected_signs("Rahu", rahu_sign))
    )
    love_unconventional_yoga = bool(link_5_7 or rahu_5_7_link)

    # 5C. Multiple Marriages (Bahu-Kalatra Yoga — Vol. 1 Ch. 18 & Vol. 2 Ch. 83)
    dual_sign_bahu = (h7_lord_sign in DUAL_SIGNS and ven_sign in DUAL_SIGNS and (h7_lord_afflicted or bool(h7_malefics)))
    dusthana_bahu = (
        h7_lord_house in (6, 8, 12)
        and bool(h7_malefics)
        and (len(occupants_by_sign.get(h2_sign, [])) + len(occupants_by_sign.get(h11_sign, [])) >= 2)
    )
    bahu_kalatra_yoga = bool(dual_sign_bahu or dusthana_bahu)

    # 5D. Delayed Marriage (Papakartari on Venus or Venus in 6/8/12)
    ven_prev_sign = _sign_offset(ven_sign, 12) if ven_sign else 0
    ven_next_sign = _sign_offset(ven_sign, 2) if ven_sign else 0
    ven_papakartari = (
        bool(ven_sign)
        and any(p in malefics for p in occupants_by_sign.get(ven_prev_sign, []))
        and any(p in malefics for p in occupants_by_sign.get(ven_next_sign, []))
    )
    ven_house_from_moon = _house_from(ven_sign, moon_sign) if (ven_sign and moon_sign) else 0
    delayed_marriage_yoga = bool(
        (sat_house == 7 or h7_sign in _graha_aspected_signs("Saturn", sat_sign) or sat_sign in (h7_lord_sign, ven_sign))
        or ven_papakartari
        or (ven_house in (6, 8, 12))
        or (ven_house_from_moon in (6, 8, 12))
    )

    # 5E. Denial / Asceticism (Pravrajya Yoga — Vol. 2 Ch. 82)
    four_plus_cluster_signs = [
        s for s in range(1, 13)
        if len([p for p in occupants_by_sign[s] if p in SEVEN_PLANETS]) >= 4
    ]
    pravrajya_cluster = False
    for cs in four_plus_cluster_signs:
        disp = SIGN_LORDS[cs]
        if not bool((d1.get(disp) or {}).get("combust", False)) and not _is_debilitated(disp, p_sign.get(disp, 0)):
            pravrajya_cluster = True

    moon_drek_lord = _drekkana_lord(moon_sign, p_deg.get("Moon", 0.0)) if moon_sign else ""
    sat_aspects_moon = bool(moon_sign and (sat_sign == moon_sign or moon_sign in _graha_aspected_signs("Saturn", sat_sign)))
    pravrajya_sat_moon = (
        sat_house in (1, 7)
        and sat_aspects_moon
        and moon_drek_lord in ("Saturn", "Mars")
    )
    severe_total_affliction = (
        bool(h7_malefics) and not bool(h7_benefics or h7_benefic_aspects)
        and h7_lord_afflicted and not h7_lord_has_benefic_support
        and (ven_house in (6, 8, 12) or ven_combust or _is_debilitated("Venus", ven_sign))
        and ul2_severe_affliction
    )
    pravrajya_denial_yoga = bool(pravrajya_cluster or pravrajya_sat_moon or severe_total_affliction)

    # 5F. Kuja / Mangala Dosha & All Parashari Bhanga Rules (Vol. 2 Ch. 83)
    kuja_houses = {1, 2, 4, 7, 8, 12}
    mars_from_lagna = mars_house
    mars_from_moon = _house_from(mars_sign, moon_sign) if (mars_sign and moon_sign) else 0
    mars_from_venus = _house_from(mars_sign, ven_sign) if (mars_sign and ven_sign) else 0

    kuja_from: List[str] = []
    if mars_from_lagna in kuja_houses:
        kuja_from.append(f"Lagna ({mars_from_lagna}H)")
    if mars_from_moon in kuja_houses:
        kuja_from.append(f"Moon ({mars_from_moon}H)")
    if mars_from_venus in kuja_houses:
        kuja_from.append(f"Venus ({mars_from_venus}H)")
    kuja_raw_present = bool(kuja_from)

    kuja_bhanga_reasons: List[str] = []
    if kuja_raw_present and mars_sign:
        if _is_dignified("Mars", mars_sign):
            kuja_bhanga_reasons.append(f"Mars in Own/Exalted sign ({SIGN_NAMES[mars_sign]})")
        # House-specific sign exemptions from Lagna
        exempt_map = {
            2: {3, 6},      # 2H in Gemini/Virgo
            12: {2, 7},     # 12H in Taurus/Libra
            4: {1, 8},      # 4H in Aries/Scorpio
            7: {4, 10},     # 7H in Cancer/Capricorn
            8: {9, 12},     # 8H in Sagittarius/Pisces
        }
        if mars_sign in exempt_map.get(mars_from_lagna, set()):
            kuja_bhanga_reasons.append(f"Classical House-Sign Exemption (Mars in {mars_from_lagna}H in {SIGN_NAMES[mars_sign]})")
        jup_on_mars = (jup_sign == mars_sign) or (mars_sign in _graha_aspected_signs("Jupiter", jup_sign))
        ven_on_mars = (ven_sign == mars_sign) or (mars_sign in _graha_aspected_signs("Venus", ven_sign))
        if jup_on_mars and not _is_debilitated("Jupiter", jup_sign):
            kuja_bhanga_reasons.append("Strong Jupiter conjoins/aspects Mars")
        if ven_on_mars and not _is_debilitated("Venus", ven_sign):
            kuja_bhanga_reasons.append("Strong Venus conjoins/aspects Mars")
        if bool(h8_benefics) or h8_lord_strong:
            kuja_bhanga_reasons.append("Protected 8th House (Mangalya Sthana benefic/strong 8L)")

    if not kuja_raw_present:
        kuja_verdict = "Absent"
    elif kuja_bhanga_reasons:
        kuja_verdict = "Cancelled (Bhanga)"
    else:
        kuja_verdict = "Active (Unmitigated)"

    module_5_yogas = {
        "early_harmonious_yoga": early_harmonious_yoga,
        "love_unconventional_yoga": love_unconventional_yoga,
        "parivartana_5_7": parivartana_5_7,
        "bahu_kalatra_yoga": bahu_kalatra_yoga,
        "delayed_marriage_yoga": delayed_marriage_yoga,
        "venus_papakartari": ven_papakartari,
        "pravrajya_denial_yoga": pravrajya_denial_yoga,
        "pravrajya_details": {
            "four_plus_planet_cluster": pravrajya_cluster,
            "saturn_moon_drekkana_ascetic": pravrajya_sat_moon,
            "severe_unmitigated_affliction": severe_total_affliction,
        },
        "kuja_dosha": {
            "raw_present": kuja_raw_present,
            "triggered_from": kuja_from,
            "bhanga_applied": bool(kuja_bhanga_reasons),
            "bhanga_reasons": kuja_bhanga_reasons,
            "verdict": kuja_verdict,
        },
    }

    # =========================================================================
    # MODULE 6: ASHTAKAVARGA & GOCHARA / KAKSHYA VERIFICATION (Ch. 66-72, 53)
    # =========================================================================
    sav_7 = _get_sav_for_sign(sav_map, h7_sign)
    sav_2 = _get_sav_for_sign(sav_map, h2_sign)
    sav_11 = _get_sav_for_sign(sav_map, h11_sign)
    venus_bav_7 = _get_bav_for_sign(bav_map, "Venus", h7_sign)
    venus_bav_natal = _get_bav_for_sign(bav_map, "Venus", ven_sign) if ven_sign else None

    if sav_7 > 30:
        sav_7_grade = "High (>30 bindus: supportive spouse & smooth marital life)"
    elif sav_7 >= 25:
        sav_7_grade = "Average (25-30 bindus: balanced stability)"
    else:
        comp = "compensated by strong 2H/11H SAV" if (sav_2 >= 28 or sav_11 >= 28) else "requires 2H/11H strengthening & patience"
        sav_7_grade = f"Low (<25 bindus: struggle/delay; {comp})"

    # Vivaha Saham & Kakshya
    vivaha_saham_lon = (lagna_lon + p_lon.get(h7_lord, 0.0)) % 360.0
    vivaha_saham_sign = int(vivaha_saham_lon // 30.0) + 1
    vivaha_saham_deg = vivaha_saham_lon % 30.0

    transits = _extract_transit_positions(packet)
    double_transit_active = False
    double_transit_details = "Live transit (Gochara) data not attached; run with live Gochara for exact wedding window."
    kakshya_lord_active = ""

    if "Jupiter" in transits and "Saturn" in transits:
        t_jup = transits["Jupiter"]["sign_num"]
        t_sat = transits["Saturn"]["sign_num"]
        targets: Set[int] = {s for s in (h7_sign, h7_lord_sign, ven_sign, d9_h7_sign) if 1 <= s <= 12}
        # Include 1st/5th/11th trinal activation to 7th house
        targets.update({_sign_offset(h7_sign, 5), _sign_offset(h7_sign, 9)})

        jup_hits = ({t_jup} | _graha_aspected_signs("Jupiter", t_jup)) & targets
        sat_hits = ({t_sat} | _graha_aspected_signs("Saturn", t_sat)) & targets
        if jup_hits and sat_hits:
            double_transit_active = True
            t_jup_deg = float(transits["Jupiter"].get("degree_in_sign", 15.0))
            k_idx = min(7, int(t_jup_deg // 3.75))
            kakshya_lord_active = KAKSHYA_LORDS[k_idx]
            double_transit_details = (
                f"ACTIVE Double Transit: Jupiter ({SIGN_NAMES[t_jup]}, Kakshya={kakshya_lord_active}) & "
                f"Saturn ({SIGN_NAMES[t_sat]}) activate marriage axes {[SIGN_NAMES[s] for s in sorted(jup_hits | sat_hits)]}."
            )
        else:
            double_transit_details = (
                f"Standby: Transit Jupiter ({SIGN_NAMES[t_jup]}) & Saturn ({SIGN_NAMES[t_sat]}) "
                f"do not simultaneously activate D1/D9 7th axes."
            )

    module_6_av_gochara = {
        "sav_7th_house": sav_7,
        "sav_2nd_house": sav_2,
        "sav_11th_house": sav_11,
        "sav_7th_verdict": sav_7_grade,
        "venus_bav_in_7th": venus_bav_7,
        "venus_bav_in_natal_sign": venus_bav_natal,
        "vivaha_saham": {
            "sign": SIGN_NAMES[vivaha_saham_sign],
            "degree_in_sign": round(vivaha_saham_deg, 2),
        },
        "double_transit_active": double_transit_active,
        "active_jupiter_kakshya_lord": kakshya_lord_active,
        "double_transit_details": double_transit_details,
    }

    # =========================================================================
    # MODULE 7: ALGORITHMIC RULE TABLE (VIV-01 TO VIV-25)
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
        "VIV-01",
        h7_lord_house == 7 and not h7_lord_afflicted,
        "D1 (7th House/Lord)",
        "7th Lord in 7th House (Own Sign), unafflicted by malefics",
        "Handsome, virtuous, wealthy spouse; strong mutual attachment and stable marriage.",
        f"7L {h7_lord} in {h7_lord_house}H ({SIGN_NAMES.get(h7_lord_sign, '')}), afflicted={h7_lord_afflicted}",
        "Vol. 1, Ch. 24",
    )
    _add_rule(
        "VIV-02",
        h7_lord_house in (2, 11) and h7_lord_has_benefic_support,
        "D1 (2nd/7th/11th)",
        "7th Lord in 2nd or 11th House, connected to Benefics",
        "Financial prosperity and family expansion via spouse; multiple alliances if afflicted.",
        f"7L {h7_lord} in {h7_lord_house}H, benefic_support={h7_lord_has_benefic_support}",
        "Vol. 1, Ch. 24",
    )
    _add_rule(
        "VIV-03",
        h7_lord_house in (6, 8, 12) and not h7_lord_has_benefic_support,
        "D1 (6th/8th/12th)",
        "7th Lord in 6th, 8th, or 12th House without Benefic aspect",
        "Delayed marriage, marital discord, spouse ill-health, or separation/foreign residence.",
        f"7L {h7_lord} in {h7_lord_house}H, benefic_support={h7_lord_has_benefic_support}",
        "Vol. 1, Ch. 24",
    )
    _add_rule(
        "VIV-04",
        bool(h7_benefics),
        "D1 (7th House)",
        "Natural Benefic (Jupiter/Venus/Mercury/Waxing Moon) in 7th House",
        "Noble, attractive, and supportive spouse; high domestic harmony.",
        f"7H benefics: {h7_benefics or 'None'}",
        "Vol. 1, Ch. 18",
    )
    _add_rule(
        "VIV-05",
        any(p in ("Saturn", "Rahu") for p in h7_occupants) and not bool(h7_benefic_aspects or h7_benefics),
        "D1 (7th House)",
        "Saturn or Rahu in 7th House without Benefic aspect",
        "Delayed marriage, older or unconventional/foreign spouse, or karmic friction.",
        f"7H occupants={h7_occupants}, benefic_aspects={h7_benefic_aspects}",
        "Vol. 1, Ch. 18",
    )
    _add_rule(
        "VIV-06",
        bahu_kalatra_yoga,
        "D1 (Rashi/7th/Venus)",
        "7th Lord and Venus in Dual Signs (Dvisvabhava) + Affliction (Bahu-Kalatra)",
        "Strong yoga for multiple marriages or serial relationships (Bahu-Kalatra).",
        f"7L sign={SIGN_NAMES.get(h7_lord_sign, '')}, Venus sign={SIGN_NAMES.get(ven_sign, '')}, dual_bahu={dual_sign_bahu}, dusthana_bahu={dusthana_bahu}",
        "Vol. 1, Ch. 18",
    )
    _add_rule(
        "VIV-07",
        parivartana_5_7,
        "D1 (5th & 7th Lords)",
        "Mutual Exchange (Parivartana) between 5th Lord and 7th Lord",
        "Love marriage or deep romantic attachment culminating in auspicious union.",
        f"5L {h5_lord} in {p_house.get(h5_lord)}H, 7L {h7_lord} in {h7_lord_house}H",
        "Vol. 1, Ch. 18 & Ch. 24",
    )
    _add_rule(
        "VIV-08",
        (f"7L {h7_lord}" in vargottama_factors) or ("Venus" in vargottama_factors),
        "D1 & D9 Synthesis",
        "7th Lord or Venus is Vargottama (Same sign in D1 & D9)",
        "High marital resilience and stability; neutralizes minor D1 afflictions.",
        f"Vargottama factors: {vargottama_factors or 'None'}",
        "Vol. 1, Ch. 6 & Ch. 7",
    )
    _add_rule(
        "VIV-09",
        bool(neecha_navamsa_flags),
        "D9 (Navamsa)",
        "D1 7th Lord or Venus placed in Neecha (Debilitated) Navamsa",
        "Erosion of marital happiness post-marriage despite outward D1 promise.",
        "; ".join(neecha_navamsa_flags) or f"7L D9={h7_lord_d9_dignity}, Venus D9={ven_d9_dignity}",
        "Vol. 1, Ch. 7 & Vol. 2, Ch. 53",
    )
    _add_rule(
        "VIV-10",
        bool(d1_7l_d9_7l_relation),
        "D1 & D9 Synthesis",
        "Mutual Aspect/Conjunction/Exchange of D1 7th Lord & D9 7th Lord",
        "Strong alignment between external marriage event and deep soul compatibility.",
        "; ".join(d1_7l_d9_7l_relation) or f"D1 7L={h7_lord}, D9 7L={d9_h7_lord} (no direct link)",
        "Vol. 1, Ch. 6-7",
    )
    _add_rule(
        "VIV-11",
        bool(ul_inf["benefics"] or ul_inf["exalted_occupants"]),
        "UL (12th Arudha)",
        "Upapada Lagna (UL) occupied or aspected by Exalted/Benefic Planet",
        "Spouse from an affluent, noble, and respected lineage; harmonious union.",
        f"UL={SIGN_NAMES[ul_sign]} | Benefics={ul_inf['benefics']} | Exalted={ul_inf['exalted_occupants']}",
        "Vol. 1, Ch. 30",
    )
    _add_rule(
        "VIV-12",
        ul2_severe_affliction,
        "2nd from UL",
        "Malefics (Rahu/Saturn/Mars) in 2nd from UL without Benefic relief",
        "Termination/separation of first marriage; lifespan threat to marriage bond.",
        f"2nd from UL={SIGN_NAMES[ul_2_sign]} | Malefics={ul2_malefics_occ} | Relief={ul2_has_benefic_relief}",
        "Vol. 1, Ch. 30",
    )
    _add_rule(
        "VIV-13",
        ul8_benefic_second_marriage,
        "8th from UL",
        "Benefics in/aspecting 8th from UL when 2nd from UL is afflicted",
        "Successful and harmonious second marriage following failure of first union.",
        f"8th from UL={SIGN_NAMES[ul_8_sign]} | Benefics={ul8_inf['benefics']} | 2nd_UL_afflicted={ul2_severe_affliction}",
        "Vol. 1, Ch. 30",
    )
    _add_rule(
        "VIV-14",
        ul8_malefic_longevity_risk,
        "8th from UL",
        "Malefics in 8th from UL without Benefic aspect",
        "Chronic health vulnerability or shortened longevity for the spouse.",
        f"8th from UL={SIGN_NAMES[ul_8_sign]} | Occupants={ul8_inf['occupants']} | Benefics={ul8_inf['benefics']}",
        "Vol. 1, Ch. 30",
    )
    _add_rule(
        "VIV-15",
        kuja_raw_present and not bool(kuja_bhanga_reasons),
        "D1 (Mars Position)",
        "Mars in 1, 2, 4, 7, 8, or 12 from Lagna/Moon/Venus (Unmitigated)",
        "Kuja Dosha: Marital friction, temperamental clashes, or threat to spouse longevity.",
        f"Mars from Lagna={mars_from_lagna}H, Moon={mars_from_moon}H, Venus={mars_from_venus}H | Verdict={kuja_verdict}",
        "Vol. 2, Ch. 83",
    )
    _add_rule(
        "VIV-16",
        kuja_raw_present and bool(kuja_bhanga_reasons),
        "D1 (Mars/Jupiter)",
        "Kuja Dosha Mars in Own/Exalted sign, House Exemption, OR Aspected by Strong Jupiter/Venus",
        "Kuja Dosha Bhanga: Cancellation of marital danger and discord.",
        "; ".join(kuja_bhanga_reasons) if kuja_bhanga_reasons else "Not applicable",
        "Vol. 2, Ch. 83",
    )
    _add_rule(
        "VIV-17",
        bool(h8_benefics),
        "D1 (8th House - Mangalya Sthana)",
        "8th House (Mangalya Sthana) occupied by Natural Benefic",
        "Long-lived spouse, sustained marital bliss (Saubhagya), and wealth (key in female charts).",
        f"8H ({SIGN_NAMES[h8_sign]}) benefics={h8_benefics or 'None'}",
        "Vol. 2, Ch. 83",
    )
    _add_rule(
        "VIV-18",
        pravrajya_denial_yoga,
        "D1 (Pravrajya Yoga)",
        "4+ Strong Planets conjoined in 1 House OR Saturn-Moon Ascetic Yoga",
        "Renunciation (Sannyasa), celibacy, or total denial of worldly marriage.",
        f"4+Cluster={pravrajya_cluster}, Sat-Moon={pravrajya_sat_moon}, SevereAffliction={severe_total_affliction}",
        "Vol. 2, Ch. 82",
    )
    _add_rule(
        "VIV-19",
        venus_dasha_eligible and ("Venus" in (md, ad) or not (md or ad)),
        "Vimshottari Dasha",
        "Dasha/Bhukti of Venus in Kendra/Trikona/11th/Own/Exalted Sign",
        "Primary timing trigger for marriage ceremony (Vivaha) and conjugal joy.",
        f"Venus {ven_house}H ({ven_dignity}), Active MD/AD={md or '-'}/{ad or '-'}",
        "Vol. 2, Ch. 54-60 (57.50)",
    )
    _add_rule(
        "VIV-20",
        h7l_dasha_eligible and (h7_lord in (md, ad) or any(p in (md, ad) for p in h7_occupants) or not (md or ad)),
        "Vimshottari Dasha",
        "Dasha/Bhukti of 7th Lord or Planet in 7th (Strong/Well-placed)",
        "Direct activation of marriage event; note secondary Maraka health caution.",
        f"7L {h7_lord} ({h7_lord_house}H), 7H planets={h7_occupants}, Active MD/AD={md or '-'}/{ad or '-'}",
        "Vol. 2, Ch. 54-60",
    )
    _add_rule(
        "VIV-21",
        h7_lord_retro or ven_retro,
        "Vimshottari Dasha",
        "Retrograde Yogakaraka/7th Lord or Venus in Dasha resumes Direct Motion",
        "Delayed marriage materializes once planet transitions out of retrogression.",
        f"7L {h7_lord} retro={h7_lord_retro}, Venus retro={ven_retro}",
        "Vol. 2, Ch. 53 (15-16)",
    )
    _add_rule(
        "VIV-22",
        bool(chara_marriage_signs),
        "Chara Dasha (Rashi)",
        "Chara Dasha of Rashi containing 7th Lord, UL, or Benefics in 5/6/7",
        "Attainment of spouse (Daraprapati) and domestic expansion during Rashi period.",
        f"Trigger Rashis: {[SIGN_NAMES[s] for s in sorted(chara_marriage_signs)]}",
        "Vol. 2, Ch. 52 (65-66)",
    )
    _add_rule(
        "VIV-23",
        bool(kalachakra_marriage_signs),
        "Kalachakra Dasha",
        "Kalachakra Dasha of Taurus/Libra or Sign occupied by Venus",
        "Triggers marriage (Vivaha) and auspicious household celebrations.",
        f"Trigger Rashis: {[SIGN_NAMES[s] for s in kalachakra_marriage_signs]}",
        "Vol. 2, Ch. 51 (Shloka 4)",
    )
    _add_rule(
        "VIV-24",
        sav_7 > 30 and (venus_bav_7 is None or venus_bav_7 >= 5),
        "Ashtakavarga (SAV/BAV)",
        "Sarvashtakavarga (SAV) > 30 Bindus in 7th + Venus BAV >= 5 Bindus",
        "High marital satisfaction, supportive partner, and smooth post-marital life.",
        f"7H SAV={sav_7}, Venus BAV in 7H={venus_bav_7 if venus_bav_7 is not None else 'N/A'}",
        "Vol. 1, Ch. 66-72 & Vol. 2, 53.23",
    )
    _add_rule(
        "VIV-25",
        double_transit_active,
        "Gochara + Ashtakavarga",
        "Double Transit of Jupiter & Saturn over D1/D9 7th House/Lord in Kakshya",
        "Pinpoints exact year/month of wedding when transiting a bindu-fortified Kakshya.",
        double_transit_details,
        "Vol. 1, Ch. 72 (Kakshya)",
        status_override=("TRIGGERED" if double_transit_active else ("STANDBY" if not transits else "NOT_TRIGGERED")),
    )

    # =========================================================================
    # WEIGHTED MARITAL STABILITY SCORE & MACRO VERDICT
    # =========================================================================
    score = 60
    if h7_lord_house in (1, 2, 4, 5, 7, 9, 10, 11):
        score += 8
    elif h7_lord_house in (6, 8, 12):
        score -= 10
    if h7_benefics or h7_benefic_aspects:
        score += 8
    if h7_malefics and not (h7_benefics or h7_benefic_aspects):
        score -= 8
    if vargottama_factors:
        score += 8
    if neecha_navamsa_flags:
        score -= 12
    if d1_7l_d9_7l_relation:
        score += 6
    if ul_inf["benefics"]:
        score += 6
    if ul2_severe_affliction:
        score -= 14
    if kuja_verdict == "Active (Unmitigated)":
        score -= 10
    elif kuja_verdict == "Cancelled (Bhanga)":
        score += 4
    if sav_7 > 30:
        score += 6
    elif sav_7 and sav_7 < 25:
        score -= 6
    if pravrajya_denial_yoga:
        score -= 15
    score = max(10, min(98, score))

    if pravrajya_denial_yoga:
        promise = "Ascetic / Denial Caution (Pravrajya / Severe Affliction)"
    elif score >= 75:
        promise = "Strong & Harmonious Marriage Promise"
    elif score >= 55:
        promise = "Moderate & Sustainable Marriage Promise"
    else:
        promise = "Challenging / Delayed — Remedial & Matching Care Advised"

    marriage_types: List[str] = []
    if love_unconventional_yoga:
        marriage_types.append("Love / Unconventional Indicators Active")
    else:
        marriage_types.append("Traditional / Family-Supported Indicators")
    if bahu_kalatra_yoga:
        marriage_types.append("Multiple Alliance Caution (Bahu-Kalatra)")
    if ul8_benefic_second_marriage:
        marriage_types.append("Second Marriage Support via 8th from UL")

    triggered_rules = [r for r in rules if r["triggered"]]

    return {
        "status": "ok",
        "source_text": "Brihat Parashara Hora Shastra (Vol. 1 & 2, Dr. Suresh Chandra Mishra Ed.)",
        "summary": {
            "marriage_promise": promise,
            "marital_stability_score": score,
            "timing_tendency": timing_tendency,
            "kuja_dosha_verdict": kuja_verdict,
            "marriage_type_indicators": marriage_types,
            "rules_audited": len(rules),
            "rules_triggered": len(triggered_rules),
        },
        "module_1_d1_kalatra": module_1_d1,
        "module_2_d9_navamsa": module_2_d9,
        "module_3_upapada": module_3_ul,
        "module_4_timing": module_4_timing,
        "module_5_yogas_kuja": module_5_yogas,
        "module_6_av_gochara": module_6_av_gochara,
        "module_7_rules": rules,
        "triggered_rules": triggered_rules,
    }
