import json
import os
import urllib.error
import urllib.request
from datetime import datetime, timezone
from typing import Any, Dict, List, Optional, Tuple

SEVEN_PLANETS = ["Su", "Mo", "Ma", "Me", "Ju", "Ve", "Sa"]
CHARA_KARAKA_LABELS_7 = ["AK", "AmK", "BK", "MK", "PK", "GK", "DK"]

SIGN_LORDS = {
    1: "Ma",
    2: "Ve",
    3: "Me",
    4: "Mo",
    5: "Su",
    6: "Me",
    7: "Ve",
    8: "Ma",
    9: "Ju",
    10: "Sa",
    11: "Sa",
    12: "Ju",
}

EXALTATION_SIGN = {
    "Su": 1,
    "Mo": 2,
    "Ma": 10,
    "Me": 6,
    "Ju": 4,
    "Ve": 12,
    "Sa": 7,
}

DEBILITATION_SIGN = {
    "Su": 7,
    "Mo": 8,
    "Ma": 4,
    "Me": 12,
    "Ju": 10,
    "Ve": 6,
    "Sa": 1,
}

ASPECT_OFFSETS = {
    "Su": [7],
    "Mo": [7],
    "Me": [7],
    "Ve": [7],
    "Ma": [4, 7, 8],
    "Ju": [5, 7, 9],
    "Sa": [3, 7, 10],
    "Ra": [5, 7, 9],
    "Ke": [5, 7, 9],
}


def get_house_sign(lagna_sign: int, house_num: int) -> int:
    return (((int(lagna_sign) - 1) + (int(house_num) - 1)) % 12) + 1


def get_lord_for_house(chart_section: Dict[str, Any], house_num: int) -> Optional[str]:
    lagna_sign = chart_section.get("lagna_sign")
    if lagna_sign is None:
        return None
    h_sign = get_house_sign(int(lagna_sign), house_num)
    return SIGN_LORDS.get(h_sign)


def _planets_in_house(chart_section: Dict[str, Any], house_num: int) -> List[str]:
    planets = chart_section.get("planets", {})
    return [p for p, pdata in planets.items() if pdata.get("house") == house_num]


def _planet_house(chart_section: Dict[str, Any], planet: str) -> Optional[int]:
    pdata = chart_section.get("planets", {}).get(planet)
    if isinstance(pdata, dict) and isinstance(pdata.get("house"), int):
        return pdata["house"]
    return None


def get_aspects_on_house(chart_section: Dict[str, Any], target_house: int) -> List[str]:
    planets = chart_section.get("planets", {})
    aspecting: List[str] = []
    for p_name, pdata in planets.items():
        src_h = pdata.get("house")
        if not isinstance(src_h, int):
            continue
        for off in ASPECT_OFFSETS.get(p_name, [7]):
            aspected_h = (((src_h - 1) + off) % 12) + 1
            if aspected_h == target_house:
                aspecting.append(p_name)
                break
    return aspecting


def evaluate_ashtakavarga_architecture(
    d1: Dict[str, Any],
    sav: Optional[Dict[Any, Any]] = None,
    bav: Optional[Dict[str, Dict[Any, Any]]] = None,
    sav_metrics: Optional[Dict[str, Any]] = None,
) -> Dict[str, Any]:
    """
    Evaluates Ashtakavarga chart structure (Rashi 1..12 SAV/BAV table and target 10th/6th signs).
    Note: Classical Ashtakavarga tables (like Rashi 1..12) map bindus by Rashi/Sign (1..12).
    """
    sav_raw = sav or (sav_metrics.get("sav", {}) if isinstance(sav_metrics, dict) else {})
    sign_sav: Dict[int, int] = {}
    for s in range(1, 13):
        val = sav_raw.get(str(s), sav_raw.get(s, 28))
        try:
            sign_sav[s] = int(val)
        except (TypeError, ValueError):
            sign_sav[s] = 28

    lagna_sign = d1.get("lagna_sign")
    tenth_sign = get_house_sign(int(lagna_sign), 10) if isinstance(lagna_sign, int) else 10
    sixth_sign = get_house_sign(int(lagna_sign), 6) if isinstance(lagna_sign, int) else 6

    sav_at_10th_sign = sign_sav.get(tenth_sign, 28)
    sav_at_6th_sign = sign_sav.get(sixth_sign, 28)

    dominant_signs = [s for s, pts in sign_sav.items() if pts >= 30]
    extraordinary_signs = [s for s, pts in sign_sav.items() if pts >= 35]
    suppressed_signs = [s for s, pts in sign_sav.items() if pts <= 24]

    bav_map = bav or (sav_metrics.get("bav", {}) if isinstance(sav_metrics, dict) else {})
    active_bav_in_10th_sign: List[Dict[str, Any]] = []
    if isinstance(bav_map, dict):
        for p_name, p_bins in bav_map.items():
            if not isinstance(p_bins, dict):
                continue
            pts = p_bins.get(str(tenth_sign), p_bins.get(tenth_sign))
            if isinstance(pts, (int, float)) and pts >= 6:
                active_bav_in_10th_sign.append({"planet": p_name, "bindus_in_10th_sign": int(pts)})

    # Normalize SAV strength into [0.0, 1.0] (28 = neutral ~0.55, 35+ = strong ~0.90+, <=24 = friction ~0.25)
    normalized_sav_10 = round(max(0.0, min(1.0, 0.55 + (sav_at_10th_sign - 28) * 0.05)), 4)
    if active_bav_in_10th_sign:
        normalized_sav_10 = round(min(1.0, normalized_sav_10 + min(0.15, 0.05 * len(active_bav_in_10th_sign))), 4)

    return {
        "sign_sav": sign_sav,
        "tenth_house_sign": tenth_sign,
        "sixth_house_sign": sixth_sign,
        "sav_at_10th_sign": sav_at_10th_sign,
        "sav_at_6th_sign": sav_at_6th_sign,
        "high_energy_focus": sav_at_10th_sign >= 30,
        "extraordinary_dominance": sav_at_10th_sign >= 35,
        "low_interest_friction": sav_at_10th_sign <= 24,
        "dominant_signs": dominant_signs,
        "extraordinary_signs": extraordinary_signs,
        "suppressed_signs": suppressed_signs,
        "active_bav_in_10th_sign": active_bav_in_10th_sign,
        "normalized_sav_10": normalized_sav_10,
    }


def compute_chara_karakas(d1: Dict[str, Any], include_rahu_8: bool = False) -> Dict[str, Any]:
    planets = d1.get("planets", {})
    pool = list(SEVEN_PLANETS) + (["Ra"] if include_rahu_8 else [])
    scored: List[Tuple[str, float]] = []

    for p in pool:
        pdata = planets.get(p)
        if not isinstance(pdata, dict) or "deg" not in pdata:
            continue
        try:
            deg_val = float(pdata["deg"])
        except (TypeError, ValueError):
            continue
        rem = round(deg_val % 30.0, 6)
        if p == "Ra" and bool(pdata.get("is_retrograde", pdata.get("retrograde", True))):
            rem = round(30.0 - rem, 6)
        scored.append((p, rem))

    scored.sort(key=lambda item: item[1], reverse=True)
    labels = CHARA_KARAKA_LABELS_7 if not include_rahu_8 else [
        "AK", "AmK", "BK", "MK", "PiK", "PK", "GK", "DK"
    ]

    karaka_map: Dict[str, Optional[Dict[str, Any]]] = {lbl: None for lbl in labels}
    planet_to_karaka: Dict[str, str] = {}

    for idx, (p_name, deg_rem) in enumerate(scored):
        if idx >= len(labels):
            break
        lbl = labels[idx]
        karaka_map[lbl] = {"planet": p_name, "degree_in_sign": round(deg_rem, 4)}
        planet_to_karaka[p_name] = lbl

    ak_info = karaka_map.get("AK") or {}
    amk_info = karaka_map.get("AmK") or {}

    return {
        "system": "8_karaka_with_rahu" if include_rahu_8 else "7_karaka_standard",
        "ak_planet": ak_info.get("planet"),
        "ak_degree": ak_info.get("degree_in_sign"),
        "amk_planet": amk_info.get("planet"),
        "amk_degree": amk_info.get("degree_in_sign"),
        "karakas": karaka_map,
        "planet_to_karaka": planet_to_karaka,
    }


def evaluate_karakamsa_and_swamsha(
    d1: Dict[str, Any],
    d9: Dict[str, Any],
    k_metrics: Optional[Dict[str, Any]] = None,
    include_rahu_8: bool = False,
) -> Dict[str, Any]:
    chara = compute_chara_karakas(d1, include_rahu_8=include_rahu_8)
    ak_planet = chara.get("ak_planet")
    amk_planet = chara.get("amk_planet")

    d9_planets = d9.get("planets", {})
    swamsha_sign = d9.get("lagna_sign")

    if isinstance(k_metrics, dict) and k_metrics.get("karakamsa_sign") is not None:
        karakamsa_sign = int(k_metrics["karakamsa_sign"])
    else:
        ak_d9_sign = d9_planets.get(ak_planet, {}).get("sign") if ak_planet else None
        karakamsa_sign = int(ak_d9_sign) if isinstance(ak_d9_sign, int) else (
            int(swamsha_sign) if isinstance(swamsha_sign, int) else 1
        )

    is_swamsha_aligned = isinstance(swamsha_sign, int) and (int(swamsha_sign) == karakamsa_sign)

    k_houses_map: Dict[str, int] = {}
    k_1_5_10_planets: List[str] = []
    vectors: Dict[str, float] = {}
    niches: List[str] = []

    if karakamsa_sign in (8, 11):
        vectors["RESEARCH_OCCULT_SYSTEMS"] = round(vectors.get("RESEARCH_OCCULT_SYSTEMS", 0.0) + 0.70, 2)
        niches.append("DEEP_SYSTEMS_AND_OCCULT_RESEARCH")

    for p_name, pdata in d9_planets.items():
        p_sign = pdata.get("sign")
        if not isinstance(p_sign, int):
            continue
        k_house = ((p_sign - karakamsa_sign) % 12) + 1
        k_houses_map[p_name] = k_house

        if k_house in (1, 5, 10):
            k_1_5_10_planets.append(f"{p_name}@K{k_house}")
            if p_name == "Me":
                vectors["ANALYTICAL_DATA_COMM"] = round(vectors.get("ANALYTICAL_DATA_COMM", 0.0) + 0.30, 2)
                niches.append("ANALYTICAL_SYSTEMS_AND_COMMUNICATION")
            elif p_name == "Mo" and p_sign in (4, 8, 12):
                vectors["PSYCHOLOGY_INTUITIVE_DIAGNOSTICS"] = round(
                    vectors.get("PSYCHOLOGY_INTUITIVE_DIAGNOSTICS", 0.0) + 0.30, 2
                )
                niches.append("INTUITIVE_PSYCHOLOGY_AND_DIAGNOSTICS")
            elif p_name in ("Ke", "Ra"):
                vectors["UNCONVENTIONAL_DEEP_DECODING"] = round(
                    vectors.get("UNCONVENTIONAL_DEEP_DECODING", 0.0) + 0.35, 2
                )
                niches.append("UNCONVENTIONAL_PATTERN_DECODING")
            elif p_name in ("Ma", "Su"):
                vectors["TECHNICAL_EXECUTION_STRATEGY"] = round(
                    vectors.get("TECHNICAL_EXECUTION_STRATEGY", 0.0) + 0.25, 2
                )
                niches.append("TECHNICAL_STRATEGY_AND_EXECUTION")
            elif p_name == "Ju":
                vectors["ADVISORY_PHILOSOPHY"] = round(vectors.get("ADVISORY_PHILOSOPHY", 0.0) + 0.25, 2)
                niches.append("STRATEGIC_ADVISORY")

    swamsha_houses_map: Dict[str, int] = {}
    if isinstance(swamsha_sign, int):
        for p_name, pdata in d9_planets.items():
            p_sign = pdata.get("sign")
            if isinstance(p_sign, int):
                swamsha_houses_map[p_name] = ((p_sign - int(swamsha_sign)) % 12) + 1

    su_k_house = k_houses_map.get("Su")
    su_aspects_k_lagna = (((su_k_house - 1) + 7) % 12) + 1 == 1 if isinstance(su_k_house, int) else False

    amk_d9_house = k_houses_map.get(amk_planet) if amk_planet else None
    amk_d1_house = _planet_house(d1, amk_planet) if amk_planet else None

    karakamsa_score = 0.50
    if is_swamsha_aligned:
        karakamsa_score += 0.20
    if vectors:
        karakamsa_score += min(0.30, round(max(vectors.values()) * 0.35, 4))
    karakamsa_score = round(min(1.0, karakamsa_score), 4)

    return {
        "chara_karakas": chara,
        "ak_planet": ak_planet,
        "amk_planet": amk_planet,
        "amk_d1_house": amk_d1_house,
        "amk_house_from_karakamsa": amk_d9_house,
        "karakamsa_chart": {
            "lagna_sign": karakamsa_sign,
            "houses_from_karakamsa": k_houses_map,
            "planets_in_1_5_10": k_1_5_10_planets,
            "su_aspects_karakamsa_lagna": su_aspects_k_lagna,
        },
        "swamsha_chart": {
            "lagna_sign": swamsha_sign,
            "houses_from_swamsha": swamsha_houses_map,
            "is_aligned_with_karakamsa": is_swamsha_aligned,
        },
        "soul_inclination_vectors": vectors,
        "karakamsa_niches": list(dict.fromkeys(niches)),
        "karakamsa_score": karakamsa_score,
    }


def classify_lord_placement(house: Optional[int]) -> Dict[str, Any]:
    if not isinstance(house, int):
        return {
            "house": None,
            "category": "UNKNOWN",
            "career_stability": "MODERATE",
            "authority_delta": 0.0,
            "karma_dharma_yoga": False,
            "skill_monetization_delta": 0.0,
            "niche_modifier": None,
        }

    if house in (1, 4, 7, 10):
        return {
            "house": house,
            "category": "KENDRA",
            "career_stability": "HIGH",
            "authority_delta": 0.25,
            "karma_dharma_yoga": False,
            "skill_monetization_delta": 0.0,
            "niche_modifier": None,
        }
    if house in (5, 9):
        return {
            "house": house,
            "category": "TRIKONA",
            "career_stability": "HIGH",
            "authority_delta": 0.0,
            "karma_dharma_yoga": True,
            "skill_monetization_delta": 0.25,
            "niche_modifier": None,
        }
    if house == 6:
        return {
            "house": house,
            "category": "DUSTHANA",
            "career_stability": "CHALLENGED_VIA_SERVICE",
            "authority_delta": 0.0,
            "karma_dharma_yoga": False,
            "skill_monetization_delta": 0.0,
            "niche_modifier": "DIAGNOSTICS_SERVICE_PROBLEM_SOLVING",
        }
    if house == 8:
        return {
            "house": house,
            "category": "DUSTHANA",
            "career_stability": "VOLATILE_TRANSFORMATIONAL",
            "authority_delta": 0.0,
            "karma_dharma_yoga": False,
            "skill_monetization_delta": 0.0,
            "niche_modifier": "DEEP_RESEARCH_OCCULT_TRANSFORMATION",
        }
    if house == 12:
        return {
            "house": house,
            "category": "DUSTHANA",
            "career_stability": "REMOTE_OR_ISOLATED",
            "authority_delta": 0.0,
            "karma_dharma_yoga": False,
            "skill_monetization_delta": 0.0,
            "niche_modifier": "REMOTE_DIGITAL_ISOLATED_SYSTEMS",
        }

    return {
        "house": house,
        "category": "UPACHAYA_OR_OTHER",
        "career_stability": "GRADUAL_GROWTH",
        "authority_delta": 0.0,
        "karma_dharma_yoga": False,
        "skill_monetization_delta": 0.0,
        "niche_modifier": None,
    }


def evaluate_planet_state(
    planet: Optional[str],
    pdata: Optional[Dict[str, Any]],
    chart_section: Dict[str, Any],
) -> Dict[str, Any]:
    if not planet or not isinstance(pdata, dict):
        return {
            "planet": planet,
            "states": [],
            "strength_multiplier": 1.0,
            "visibility_penalty": 0.0,
            "aspects_on_lord_house": [],
        }

    sign = pdata.get("sign")
    is_retro = bool(pdata.get("is_retrograde", pdata.get("retrograde", False)))
    is_combust = bool(pdata.get("is_combust", pdata.get("combust", False)))
    neechabhanga = bool(pdata.get("neechabhanga", False))

    is_exalted = isinstance(sign, int) and EXALTATION_SIGN.get(planet) == sign
    is_debilitated = isinstance(sign, int) and DEBILITATION_SIGN.get(planet) == sign
    is_own_sign = isinstance(sign, int) and SIGN_LORDS.get(sign) == planet

    states: List[str] = []
    multiplier = 1.0
    visibility_penalty = 0.0

    if is_exalted or is_own_sign:
        states.append("EXALTED" if is_exalted else "OWN_SIGN")
        states.append("NATURAL_MASTERY_AND_RECOGNITION")
        multiplier = 1.4
    elif is_debilitated:
        states.append("DEBILITATED")
        if neechabhanga:
            states.append("RISE_AFTER_INITIAL_STRUGGLE")
            multiplier = 1.25
        else:
            states.append("UNCONVENTIONAL_PATH_REQUIRED")
            multiplier = 0.6

    if is_retro:
        states.append("RETROGRADE")
        states.append("RE_EVALUATION_AND_DEEP_ITERATION")

    if is_combust:
        states.append("COMBUST")
        states.append("BEHIND_THE_SCENES_ARCHITECT")
        visibility_penalty = -0.25

    h_num = pdata.get("house")
    aspectors = get_aspects_on_house(chart_section, h_num) if isinstance(h_num, int) else []

    return {
        "planet": planet,
        "house": h_num,
        "sign": sign,
        "states": states,
        "strength_multiplier": multiplier,
        "visibility_penalty": visibility_penalty,
        "aspects_on_lord_house": aspectors,
    }


def evaluate_aspects_effect(aspects_on_h10: List[str], aspects_on_l10: List[str]) -> Dict[str, Any]:
    combined = list(dict.fromkeys(aspects_on_h10 + aspects_on_l10))
    flags: Dict[str, bool] = {
        "protection_and_wisdom_flag": "Ju" in combined,
        "delay_and_persistence_flag": "Sa" in combined,
        "technical_sharpness_flag": "Ma" in combined,
        "analytical_communication_flag": "Me" in combined,
        "creative_aesthetics_flag": "Ve" in combined,
        "disruptive_innovation_flag": "Ra" in combined,
    }

    weights_map = {
        "Ju": 0.25,
        "Ra": 0.25,
        "Sa": 0.20,
        "Ma": 0.20,
        "Me": 0.20,
        "Ve": 0.15,
    }
    raw_aspect_bonus = sum(weights_map.get(p, 0.0) for p in combined)
    normalized_aspect_score = round(min(1.0, 0.35 + raw_aspect_bonus * 0.65), 4)

    return {
        "flags": flags,
        "combined_aspecting_planets": combined,
        "normalized_aspect_score": normalized_aspect_score,
    }


def evaluate_tenth_house_bphs(
    d1: Dict[str, Any],
    d10: Dict[str, Any],
    d9: Optional[Dict[str, Any]] = None,
    k_metrics: Optional[Dict[str, Any]] = None,
    sav_metrics: Optional[Dict[str, Any]] = None,
    sav: Optional[Dict[Any, Any]] = None,
    bav: Optional[Dict[str, Dict[Any, Any]]] = None,
    include_rahu_8: bool = False,
) -> Dict[str, Any]:
    karakamsa_swamsha_eval = evaluate_karakamsa_and_swamsha(
        d1=d1, d9=d9 or {}, k_metrics=k_metrics, include_rahu_8=include_rahu_8
    )
    ashtakavarga_eval = evaluate_ashtakavarga_architecture(
        d1=d1, sav=sav, bav=bav, sav_metrics=sav_metrics
    )

    d1_l10 = get_lord_for_house(d1, 10)
    d10_l10 = get_lord_for_house(d10, 10)

    d1_l10_house = _planet_house(d1, d1_l10) if d1_l10 else None
    d10_l10_house = _planet_house(d10, d10_l10) if d10_l10 else None

    d1_l10_placement = classify_lord_placement(d1_l10_house)
    d10_l10_placement = classify_lord_placement(d10_l10_house)

    d1_l10_state = evaluate_planet_state(
        d1_l10, d1.get("planets", {}).get(d1_l10) if d1_l10 else None, d1
    )
    d10_l10_state = evaluate_planet_state(
        d10_l10, d10.get("planets", {}).get(d10_l10) if d10_l10 else None, d10
    )

    d10_h1_planets = _planets_in_house(d10, 1)
    d10_h10_planets = _planets_in_house(d10, 10)
    d1_h6_planets = _planets_in_house(d1, 6)

    aspects_on_h10 = list(
        dict.fromkeys(get_aspects_on_house(d10, 10) + get_aspects_on_house(d1, 10))
    )
    aspects_on_l10 = list(
        dict.fromkeys(d1_l10_state["aspects_on_lord_house"] + d10_l10_state["aspects_on_lord_house"])
    )
    aspect_eval = evaluate_aspects_effect(aspects_on_h10, aspects_on_l10)

    routine_9to5_compat = not (d10.get("lagna_sign") == 8 or "Ke" in d10_h1_planets)
    multi_disciplinary_mastery = len(d10_h10_planets) >= 3
    h10_set = set(d10_h10_planets)

    combinations_matched: List[str] = []
    niches: List[str] = []
    if {"Ju", "Ma", "Sa"}.issubset(h10_set):
        combinations_matched.append("ADVISORY_TECHNICAL_STRUCTURE")
        niches.extend(["QUANT_SYSTEMS_RESEARCH", "STRATEGIC_CONSULTING"])
    if "Ve" in h10_set:
        combinations_matched.append("CREATIVE_DESIGN_INTERFACE")
        niches.append("SYSTEM_INTERFACE_DESIGN")
    if not routine_9to5_compat:
        niches.append("MEDICAL_DIAGNOSTIC_ASTROLOGY")

    for mod in (d1_l10_placement.get("niche_modifier"), d10_l10_placement.get("niche_modifier")):
        if mod:
            niches.append(mod)
    niches.extend(karakamsa_swamsha_eval["karakamsa_niches"])
    niches = list(dict.fromkeys(niches or ["SPECIALIZED_DOMAIN_PRACTICE"]))

    independent_consulting_flag = ("Sa" in d1_h6_planets) and (
        ("Ke" in d10_h1_planets) or karakamsa_swamsha_eval["karakamsa_chart"]["su_aspects_karakamsa_lagna"]
    )

    house_base = 0.50 + (0.20 if multi_disciplinary_mastery else 0.0) + (0.15 if combinations_matched else 0.0)
    if not routine_9to5_compat:
        house_base += 0.10
    house_base = min(1.0, house_base)

    lord_base = 0.55 + d1_l10_placement["authority_delta"] + d1_l10_placement["skill_monetization_delta"]
    lord_base = min(
        1.0,
        lord_base * ((d1_l10_state["strength_multiplier"] + d10_l10_state["strength_multiplier"]) / 2.0),
    )

    vis_penalty = d1_l10_state["visibility_penalty"] + d10_l10_state["visibility_penalty"]

    # Integrated weighted score across Karakamsa/Swamsha, 10th House/Lord, Ashtakavarga, and Aspects
    final_weighted_score = round(
        max(
            0.0,
            min(
                1.0,
                (0.30 * karakamsa_swamsha_eval["karakamsa_score"])
                + (0.25 * house_base)
                + (0.20 * ashtakavarga_eval["normalized_sav_10"])
                + (0.15 * lord_base)
                + (0.10 * aspect_eval["normalized_aspect_score"])
                + vis_penalty,
            ),
        ),
        4,
    )

    career_modifiers = {
        "delay_before_breakthrough": bool(
            aspect_eval["flags"]["delay_and_persistence_flag"]
            or "RISE_AFTER_INITIAL_STRUGGLE" in d1_l10_state["states"]
            or "UNCONVENTIONAL_PATH_REQUIRED" in d1_l10_state["states"]
        ),
        "behind_the_scenes_builder": bool(vis_penalty < 0 or d1_l10_house in (8, 12) or d10_l10_house in (8, 12)),
        "deep_iteration_style": bool(
            "RE_EVALUATION_AND_DEEP_ITERATION" in d1_l10_state["states"]
            or "RE_EVALUATION_AND_DEEP_ITERATION" in d10_l10_state["states"]
            or aspect_eval["flags"]["disruptive_innovation_flag"]
        ),
        "unconventional_domain_fit": bool(
            (not routine_9to5_compat)
            or independent_consulting_flag
            or (d1_l10_house in (6, 8, 12))
            or (d10_l10_house in (6, 8, 12))
            or bool(karakamsa_swamsha_eval["soul_inclination_vectors"])
        ),
    }

    primary_archetype = (
        "INDEPENDENT_SYSTEM_ARCHITECT_AND_DIAGNOSTICIAN"
        if career_modifiers["unconventional_domain_fit"]
        else "STRUCTURED_DOMAIN_SPECIALIST"
    )

    return {
        "house": 10,
        "primary_work_archetype": primary_archetype,
        "routine_job_fit": routine_9to5_compat,
        "multi_disciplinary_mastery": multi_disciplinary_mastery,
        "combinations_matched": combinations_matched,
        "independent_consulting_flag": independent_consulting_flag,
        "recommended_niches": niches,
        "work_mode": "SOLO_AUTONOMOUS" if career_modifiers["unconventional_domain_fit"] else "COLLABORATIVE_OR_INSTITUTIONAL",
        "sav_10": ashtakavarga_eval["sav_at_10th_sign"],
        "sav_6": ashtakavarga_eval["sav_at_6th_sign"],
        "ashtakavarga_architecture": ashtakavarga_eval,
        "karakamsa_and_swamsha": karakamsa_swamsha_eval,
        "tenth_house_analysis": {
            "D1_L10": {
                "planet": d1_l10,
                "house": d1_l10_house,
                "placement": d1_l10_placement,
                "state": d1_l10_state["states"],
                "niche": d1_l10_placement["niche_modifier"] or primary_archetype,
            },
            "D10_L10": {
                "planet": d10_l10,
                "house": d10_l10_house,
                "placement": d10_l10_placement,
                "state": d10_l10_state["states"],
                "niche": d10_l10_placement["niche_modifier"] or primary_archetype,
            },
            "aspects_on_H10": aspects_on_h10,
            "aspects_on_L10": aspects_on_l10,
            "aspect_flags": aspect_eval["flags"],
            "ashtakavarga_support": {
                "tenth_house_sign": ashtakavarga_eval["tenth_house_sign"],
                "sav_at_10th_sign": ashtakavarga_eval["sav_at_10th_sign"],
                "high_energy_focus": ashtakavarga_eval["high_energy_focus"],
                "extraordinary_dominance": ashtakavarga_eval["extraordinary_dominance"],
                "low_interest_friction": ashtakavarga_eval["low_interest_friction"],
                "active_bav_in_10th_sign": ashtakavarga_eval["active_bav_in_10th_sign"],
            },
            "career_modifiers": career_modifiers,
            "final_weighted_score": final_weighted_score,
        },
        "final_weighted_score": final_weighted_score,
    }


def synthesize_blind_gemini(payload: Dict[str, Any], model: str = "gemini-2.5-flash") -> Optional[str]:
    api_key = os.environ.get("GEMINI_API_KEY")
    if not api_key:
        return None
    system_prompt = (
        "You are a strict blind BPHS 10th-house, Chara Karaka, Karakamsa/Swamsha, and Ashtakavarga macro analyst. "
        "No user identity or background is provided. Output a concise, pin-point career/karma deduction "
        "strictly from the supplied BPHS metrics."
    )
    url = f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent?key={api_key}"
    body = {
        "system_instruction": {"parts": [{"text": system_prompt}]},
        "contents": [{"role": "user", "parts": [{"text": json.dumps(payload)}]}],
        "generationConfig": {"temperature": 0.2},
    }
    req = urllib.request.Request(
        url,
        data=json.dumps(body).encode("utf-8"),
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    try:
        with urllib.request.urlopen(req, timeout=20) as resp:
            data = json.loads(resp.read().decode("utf-8"))
        parts = data.get("candidates", [{}])[0].get("content", {}).get("parts", [])
        text = "\n".join(p.get("text", "") for p in parts if "text" in p).strip()
        return text or None
    except (urllib.error.URLError, urllib.error.HTTPError, TimeoutError, ValueError, KeyError, IndexError):
        return None


def analyze_tenth_house_macro(
    chart_input: Dict[str, Any],
    use_gemini: bool = False,
    gemini_model: str = "gemini-2.5-flash",
    include_rahu_8: bool = False,
) -> Dict[str, Any]:
    d1 = chart_input.get("D1", {})
    d9 = chart_input.get("D9", {})
    d10 = chart_input.get("D10", {})
    sav = chart_input.get("SAV", {})
    bav = chart_input.get("BAV", {})
    k_metrics = chart_input.get("k_metrics")

    metrics = evaluate_tenth_house_bphs(
        d1=d1,
        d10=d10,
        d9=d9,
        k_metrics=k_metrics,
        sav=sav,
        bav=bav,
        include_rahu_8=include_rahu_8,
    )
    ai_note = synthesize_blind_gemini(metrics, model=gemini_model) if use_gemini else None

    return {
        "timestamp_utc": datetime.now(timezone.utc).isoformat(),
        "house": 10,
        "mode": "hybrid_gemini_blind" if ai_note else "deterministic_bphs",
        "metrics": metrics,
        "macro_synthesis": ai_note or metrics["primary_work_archetype"],
    }


if __name__ == "__main__":
    sample_chart = {
        "D1": {
            "lagna_sign": 4,
            "planets": {
                "Me": {"sign": 3, "deg": 28.4, "house": 3},
                "Ma": {"sign": 10, "deg": 22.5, "house": 7},
                "Ju": {"sign": 4, "deg": 19.0, "house": 1},
                "Sa": {"sign": 9, "deg": 14.2, "house": 6, "is_retrograde": True},
                "Ra": {"sign": 7, "deg": 11.0, "house": 4},
            },
        },
        "D9": {
            "lagna_sign": 1,
            "planets": {
                "Me": {"sign": 11, "house": 11},
                "Mo": {"sign": 11, "house": 11},
                "Ke": {"sign": 5, "house": 5},
            },
        },
        "D10": {
            "lagna_sign": 8,
            "planets": {
                "Ke": {"sign": 8, "house": 1},
                "Su": {"sign": 6, "house": 6, "is_combust": True},
                "Ju": {"sign": 5, "house": 10},
                "Ma": {"sign": 5, "house": 10},
                "Sa": {"sign": 5, "house": 10},
                "Ve": {"sign": 5, "house": 10},
            },
        },
        "SAV": {
            "1": 41, "2": 26, "3": 30, "4": 35, "5": 22, "6": 25,
            "7": 21, "8": 24, "9": 27, "10": 28, "11": 32, "12": 26,
        },
        "BAV": {
            "Ju": {"1": 6, "10": 5},
            "Ma": {"1": 6, "10": 3},
            "Sa": {"1": 5, "10": 6},
        },
    }
    print(json.dumps(analyze_tenth_house_macro(sample_chart, use_gemini=False), indent=2))


if "evaluate_tenth_house_bphs" in globals():
    evaluate = evaluate_tenth_house_bphs
elif "evaluate_tenth_house" in globals():
    evaluate = evaluate_tenth_house
