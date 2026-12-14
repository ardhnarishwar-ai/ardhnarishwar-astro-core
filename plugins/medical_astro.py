"""
plugins/medical_astro.py
Astromedical evaluator (v2.0):
- Trik (6/8/12) load, Maraka & Badhaka diagnostics, Balarishta screening
- Vargottama (D1 == D9) detection & diagnostic-masking flags
- Full Parashari Drishti (aspects) & Clinical Yoga engine (Guru-Chandal, Angarak, D9 clusters)
- Endocrine Gland & Organ-House Mapping (Thyroid 2H, Adrenal/Gonadal LH-FSH 8H, Pituitary/Pineal 12H)
- Multi-factor Tridosha Prakriti + Ritu (seasonal) clinical sensitivity
- Dasha Clinical Timeline & Amsa/Pinda Ayu + Ishta/Kashta Phala
"""
from __future__ import annotations

import math
from datetime import datetime
from typing import Any, Dict, List, Optional

SIGN_LORDS: Dict[int, str] = {
    1: "Mars", 2: "Venus", 3: "Mercury", 4: "Moon",
    5: "Sun", 6: "Mercury", 7: "Venus", 8: "Mars",
    9: "Jupiter", 10: "Saturn", 11: "Saturn", 12: "Jupiter",
}

SIGN_DOSHA: Dict[int, str] = {
    1: "Pitta", 5: "Pitta", 9: "Pitta",
    2: "Kapha", 4: "Kapha", 10: "Kapha", 12: "Kapha",
    3: "Vata", 6: "Vata", 7: "Vata", 11: "Vata", 8: "Pitta",
}

PLANET_DOSHA: Dict[str, str] = {
    "Sun": "Pitta",
    "Mars": "Pitta",
    "Moon": "Kapha",
    "Venus": "Kapha",
    "Jupiter": "Kapha",
    "Saturn": "Vata",
    "Mercury": "Vata",
    "Rahu": "Vata",
    "Ketu": "Pitta",
}

NATURAL_MALEFICS = {"Sun", "Mars", "Saturn", "Rahu", "Ketu"}
CLASSICAL_SEVEN = ("Sun", "Moon", "Mars", "Mercury", "Jupiter", "Venus", "Saturn")
ALL_GRAHAS = ("Sun", "Moon", "Mars", "Mercury", "Jupiter", "Venus", "Saturn", "Rahu", "Ketu")

EXALTATION_LON: Dict[str, float] = {
    "Sun": 10.0, "Moon": 33.0, "Mars": 298.0, "Mercury": 165.0,
    "Jupiter": 95.0, "Venus": 357.0, "Saturn": 200.0,
}

PINDA_MAX_YEARS: Dict[str, float] = {
    "Sun": 19.0, "Moon": 25.0, "Mars": 15.0, "Mercury": 12.0,
    "Jupiter": 15.0, "Venus": 21.0, "Saturn": 20.0,
}

SPECIAL_ASPECTS: Dict[str, tuple[int, ...]] = {
    "Mars": (4, 7, 8),
    "Jupiter": (5, 7, 9),
    "Saturn": (3, 7, 10),
    "Rahu": (5, 7, 9),
    "Ketu": (5, 7, 9),
}


def _house_of_sign(lagna_sign: int, target_sign: int) -> int:
    if not lagna_sign or not target_sign:
        return 0
    return ((target_sign - lagna_sign) % 12) + 1


def _target_house(from_house: int, offset: int) -> int:
    return ((from_house - 1 + offset - 1) % 12) + 1


def _badhaka_house(lagna_sign: int) -> int:
    mod = lagna_sign % 3
    if mod == 1:
        return 11
    if mod == 2:
        return 9
    return 7


def _angular_diff(a: float, b: float) -> float:
    diff = abs((a - b) % 360.0)
    return 360.0 - diff if diff > 180.0 else diff


def _detect_vargottama(d1: Dict[str, Any], d9: Dict[str, Any]) -> Dict[str, Any]:
    """Identify planets occupying the identical rashi in D1 and D9."""
    vargottama_list: List[Dict[str, Any]] = []
    lagna_sign = int((d1.get("Lagna") or {}).get("sign_num") or 0)
    for body in ("Lagna",) + ALL_GRAHAS:
        s1 = int((d1.get(body) or {}).get("sign_num") or 0)
        s9_raw = d9.get(body)
        s9 = int(s9_raw.get("sign_num") if isinstance(s9_raw, dict) else (s9_raw or 0))
        if s1 and s9 and s1 == s9:
            h1 = _house_of_sign(lagna_sign, s1) if body != "Lagna" else 1
            vargottama_list.append({
                "body": body,
                "sign_num": s1,
                "sign": (d1.get(body) or {}).get("sign", ""),
                "d1_house": h1,
                "chronic_masking": body in {"Rahu", "Ketu", "Moon", "Saturn"} and h1 in {2, 6, 8, 12},
            })
    masked_bodies = [x["body"] for x in vargottama_list if x["chronic_masking"]]
    return {
        "count": len(vargottama_list),
        "planets": [x["body"] for x in vargottama_list],
        "details": vargottama_list,
        "diagnostic_masking": bool(masked_bodies),
        "diagnostic_masking_note": (
            f"Vargottama {', '.join(masked_bodies)} in sensitive Trik/Maraka axis can mask symptoms in standard lab panels."
            if masked_bodies else ""
        ),
    }


def _compute_parashari_aspects_and_yogas(
    d1: Dict[str, Any],
    d9: Dict[str, Any],
    lagna_sign: int,
) -> Dict[str, Any]:
    """Compute Parashari Drishti, conjunctions, and D1/D9 clinical yogas."""
    planet_house: Dict[str, int] = {}
    house_occupants: Dict[int, List[str]] = {h: [] for h in range(1, 13)}
    for p in ALL_GRAHAS:
        s = int((d1.get(p) or {}).get("sign_num") or 0)
        if s:
            h = _house_of_sign(lagna_sign, s)
            planet_house[p] = h
            house_occupants[h].append(p)

    aspects_cast: Dict[str, List[int]] = {}
    aspects_received: Dict[int, List[str]] = {h: [] for h in range(1, 13)}
    for p, h in planet_house.items():
        offsets = SPECIAL_ASPECTS.get(p, (7,))
        targets = [_target_house(h, off) for off in offsets]
        aspects_cast[p] = targets
        for th in targets:
            aspects_received[th].append(p)

    yogas: List[Dict[str, Any]] = []

    # 1. Guru-Chandal (Jupiter conjunct or aspecting Rahu/Ketu)
    jup_h = planet_house.get("Jupiter", 0)
    rahu_h = planet_house.get("Rahu", 0)
    if jup_h and rahu_h:
        if jup_h == rahu_h:
            yogas.append({
                "name": "Guru-Chandal Conjunction",
                "house": jup_h,
                "mechanism": "conjunction",
                "clinical_impact": "Amplifies metabolic/glandular irregularity in occupied house.",
            })
        elif rahu_h in aspects_cast.get("Jupiter", []):
            yogas.append({
                "name": "Guru-Chandal Drishti Yoga",
                "house": rahu_h,
                "mechanism": f"Jupiter ({jup_h}H) aspecting Rahu ({rahu_h}H)",
                "clinical_impact": "Expands chronic glandular/metabolic fluctuation in target house axis.",
            })

    # 2. Angarak & Shani-Mangal-Shukra Tension (D1 conjunction or mutual/special aspect)
    mars_h = planet_house.get("Mars", 0)
    sat_h = planet_house.get("Saturn", 0)
    ven_h = planet_house.get("Venus", 0)
    if mars_h and sat_h:
        sat_hits_mars = mars_h in aspects_cast.get("Saturn", [])
        mars_hits_sat = sat_h in aspects_cast.get("Mars", [])
        if mars_h == sat_h or sat_hits_mars or mars_hits_sat:
            mech = (
                "conjunction"
                if mars_h == sat_h
                else f"Saturn ({sat_h}H) <-> Mars ({mars_h}H) Drishti"
            )
            with_venus = (ven_h == mars_h) or (ven_h in aspects_cast.get("Saturn", []))
            yogas.append({
                "name": "Shani-Mangal Angarak Axis" + (" + Venus Polarity" if with_venus else ""),
                "house": mars_h,
                "mechanism": mech,
                "clinical_impact": (
                    "High inflammatory/hormonal polarity; if linked with Venus/6H/8H, creates intense reproductive & emotional tension."
                ),
            })

    # 3. D9 Navamsha Cluster Confirmation (especially Libra/7, Scorpio/8, Gemini/3)
    d9_by_sign: Dict[int, List[str]] = {}
    for p in ALL_GRAHAS:
        s9_raw = d9.get(p)
        s9 = int(s9_raw.get("sign_num") if isinstance(s9_raw, dict) else (s9_raw or 0))
        if s9:
            d9_by_sign.setdefault(s9, []).append(p)

    d9_clusters: List[Dict[str, Any]] = []
    for s9, members in sorted(d9_by_sign.items()):
        if len(members) >= 3 or ({"Mars", "Saturn"}.issubset(set(members))):
            d9_clusters.append({
                "d9_sign_num": s9,
                "planets": members,
                "libra_venusian_polarity": s9 == 7,
            })

    return {
        "planet_houses": planet_house,
        "house_occupants": {str(k): v for k, v in house_occupants.items() if v},
        "aspects_cast": aspects_cast,
        "aspects_received": {str(k): v for k, v in aspects_received.items() if v},
        "clinical_yogas": yogas,
        "d9_clusters": d9_clusters,
    }


def _endocrine_gland_audit(
    d1: Dict[str, Any],
    lagna_sign: int,
    vargottama_set: set[str],
    aspect_data: Dict[str, Any],
) -> List[Dict[str, Any]]:
    """Map House + Sign + Afflictions to specific Endocrine Glands."""
    planet_house = aspect_data["planet_houses"]
    house_occs = {int(k): v for k, v in aspect_data["house_occupants"].items()}
    aspects_rx = {int(k): v for k, v in aspect_data["aspects_received"].items()}

    glands: List[Dict[str, Any]] = []

    # 1. Thyroid & Parathyroid (2nd House / Throat-Neck Axis)
    h2_occs = house_occs.get(2, [])
    h2_aspects = aspects_rx.get(2, [])
    h2_afflictors = [p for p in h2_occs + h2_aspects if p in NATURAL_MALEFICS or p == "Jupiter"]
    if h2_occs or any(p in {"Rahu", "Saturn", "Mars"} for p in h2_aspects):
        severity = "High" if ("Rahu" in h2_occs and "Rahu" in vargottama_set) else "Moderate"
        glands.append({
            "gland": "Thyroid & Parathyroid (Throat/Neck Metabolic Axis)",
            "house": 2,
            "severity": severity,
            "drivers": list(dict.fromkeys(h2_occs + h2_afflictors)),
            "mechanism": "2nd house governs throat/thyroid metabolism; nodal/malefic pressure disrupts T3/T4-TSH signaling.",
        })

    # 2. Adrenal Cortex & Gonads / LH-FSH Axis (8th House / Pelvic-Reproductive Axis)
    h8_occs = house_occs.get(8, [])
    h8_aspects = aspects_rx.get(8, [])
    h8_afflictors = [p for p in h8_occs + h8_aspects if p in NATURAL_MALEFICS]
    if h8_occs or h8_afflictors:
        severity = "High" if ("Ketu" in h8_occs and "Ketu" in vargottama_set) else "Moderate"
        glands.append({
            "gland": "Adrenal Cortex & Gonadal Axis (LH / FSH & Cortisol Balance)",
            "house": 8,
            "severity": severity,
            "drivers": list(dict.fromkeys(h8_occs + h8_afflictors)),
            "mechanism": "8th house governs pelvic/reproductive & adrenal stress response; Ketu/malefic pressure disturbs LH/FSH rhythm.",
        })

    # 3. Pituitary / Pineal & Circadian Fluid Axis (12th & 4th House)
    h12_occs = house_occs.get(12, [])
    h4_occs = house_occs.get(4, [])
    if ("Moon" in h12_occs) or any(p in NATURAL_MALEFICS for p in h12_occs + h4_occs):
        glands.append({
            "gland": "Pituitary / Pineal & Fluid-Kapha Regulation Axis",
            "house": 12 if h12_occs else 4,
            "severity": "High" if ("Moon" in h12_occs and "Moon" in vargottama_set) else "Moderate",
            "drivers": list(dict.fromkeys(h12_occs + h4_occs)),
            "mechanism": "12th/4th house lunar-saturnine load affects circadian melatonin, water retention, and Kapha sluggishness.",
        })

    # 4. Pancreas & Insulin/Digestive Axis (5th & 6th House)
    h6_occs = house_occs.get(6, [])
    h6_aspects = aspects_rx.get(6, [])
    if any(p in NATURAL_MALEFICS for p in h6_occs) and any(p in NATURAL_MALEFICS for p in h6_aspects):
        glands.append({
            "gland": "Pancreatic / Hepatic & Inflammatory Endocrine Axis",
            "house": 6,
            "severity": "Moderate",
            "drivers": list(dict.fromkeys(h6_occs + h6_aspects)),
            "mechanism": "Dual malefic pressure on 6th house (Rog Sthan) drives metabolic inflammation and insulin/androgen swing.",
        })

    return glands


def _compute_tridosha_and_ritu(
    d1: Dict[str, Any],
    lagna_sign: int,
    moon_sign: int,
    sun_sign: int,
    ref_month: Optional[int] = None,
) -> Dict[str, Any]:
    """Multi-factor Tridosha Prakriti + Ritu (seasonal) aggravation check."""
    dosha_weights = {"Vata": 0.0, "Pitta": 0.0, "Kapha": 0.0}

    lagna_lord = SIGN_LORDS.get(lagna_sign, "")
    fourth_sign = ((lagna_sign - 1 + 3) % 12) + 1 if lagna_sign else 0

    factors = [
        (SIGN_DOSHA.get(lagna_sign), 30.0),
        (PLANET_DOSHA.get(lagna_lord), 15.0),
        (SIGN_DOSHA.get(moon_sign), 25.0),
        (SIGN_DOSHA.get(sun_sign), 15.0),
        (SIGN_DOSHA.get(fourth_sign), 15.0),
    ]
    for d_type, weight in factors:
        if d_type:
            dosha_weights[d_type] += weight

    dominant_dosha = max(dosha_weights, key=lambda k: dosha_weights[k])

    month = ref_month or datetime.now().month
    if month in (11, 12, 1, 2):
        ritu = "Hemanta / Shishira (Winter)"
        aggravated = "Kapha & Vata"
    elif month in (3, 4):
        ritu = "Vasanta (Spring)"
        aggravated = "Kapha (liquefaction)"
    elif month in (5, 6):
        ritu = "Grishma (Summer)"
        aggravated = "Pitta & Vata"
    elif month in (7, 8):
        ritu = "Varsha (Monsoon)"
        aggravated = "Vata & Pitta"
    else:
        ritu = "Sharad (Autumn)"
        aggravated = "Pitta"

    seasonal_alert = (
        f"{ritu}: {dominant_dosha} Prakriti experiences heightened sensitivity ({aggravated} aggravation)."
    )

    return {
        "scores": dosha_weights,
        "dominant": dominant_dosha,
        "current_ritu": ritu,
        "aggravated_doshas": aggravated,
        "seasonal_alert": seasonal_alert,
    }


def _extract_dasha_clinical_timeline(packet: Dict[str, Any], lagna_sign: int) -> Dict[str, Any]:
    """Summarize active Mahadasha/Antardasha and upcoming Lagnesh/key shift windows."""
    dasha = packet.get("dasha") or {}
    vim = dasha.get("vimshottari") if isinstance(dasha, dict) else {}
    if not isinstance(vim, dict):
        vim = dasha if isinstance(dasha, dict) else {}

    lagna_lord = SIGN_LORDS.get(lagna_sign, "")
    current_md = vim.get("current_mahadasha") or vim.get("mahadasha") or ""
    current_ad = vim.get("current_antardasha") or vim.get("antardasha") or ""

    timeline = vim.get("timeline") or vim.get("mahadashas") or []
    upcoming_shifts: List[Dict[str, Any]] = []
    if isinstance(timeline, list):
        for item in timeline[:12]:
            if isinstance(item, dict):
                lord = item.get("planet") or item.get("lord") or ""
                start = item.get("start") or item.get("start_date") or ""
                if lord:
                    upcoming_shifts.append({
                        "lord": lord,
                        "start": str(start),
                        "is_lagnesh": lord == lagna_lord,
                    })

    return {
        "lagna_lord": lagna_lord,
        "current_mahadasha": current_md,
        "current_antardasha": current_ad,
        "upcoming_shifts": upcoming_shifts[:6],
    }


def _compute_ishta_kashta(d1: Dict[str, Any], shadbala: Dict[str, Any]) -> Dict[str, Any]:
    """Compute Ishta Phala & Kashta Phala (0-60 scale) for the 7 classical planets."""
    sb_planets = (shadbala.get("planets") if isinstance(shadbala, dict) else {}) or {}
    out: Dict[str, Any] = {}
    for p in CLASSICAL_SEVEN:
        p_info = d1.get(p) or {}
        lon = float(p_info.get("longitude") or 0.0)
        exalt = EXALTATION_LON[p]
        deb = (exalt + 180.0) % 360.0
        uccha_bala = _angular_diff(lon, deb) / 3.0

        sb_entry = sb_planets.get(p) or {}
        cheshta = sb_entry.get("cheshta_bala") or sb_entry.get("cheshta")
        if cheshta is None:
            cheshta = 45.0 if p_info.get("retrograde") else 30.0
        cheshta_bala = max(0.0, min(60.0, float(cheshta)))

        ishta = math.sqrt(max(0.0, uccha_bala * cheshta_bala))
        kashta = math.sqrt(max(0.0, (60.0 - uccha_bala) * (60.0 - cheshta_bala)))
        out[p] = {
            "uccha_bala": round(uccha_bala, 2),
            "cheshta_bala": round(cheshta_bala, 2),
            "ishta_phala": round(ishta, 2),
            "kashta_phala": round(kashta, 2),
            "net_score": round(ishta - kashta, 2),
        }
    return out


def _compute_ayu_estimates(d1: Dict[str, Any], lagna_sign: int) -> Dict[str, Any]:
    """Compute Amsa Ayu (Navamsha-based) and Pinda Ayu (Exaltation-arc based) longevity estimates."""
    amsa_contributions: Dict[str, float] = {}
    pinda_contributions: Dict[str, float] = {}

    for body in ("Lagna",) + CLASSICAL_SEVEN:
        info = d1.get(body) or {}
        lon = float(info.get("longitude") or 0.0)
        total_navamshas = lon / (360.0 / 108.0)
        raw_amsa = total_navamshas % 12.0
        if raw_amsa == 0.0:
            raw_amsa = 12.0
        factor = 1.0
        if body != "Lagna":
            if info.get("combust") and body not in ("Venus", "Saturn"):
                factor *= 0.5
            if str(info.get("dignity", "")).lower() in ("debilitated", "neecha"):
                factor *= 0.5
        amsa_contributions[body] = round(raw_amsa * factor, 2)

        if body in PINDA_MAX_YEARS:
            deb = (EXALTATION_LON[body] + 180.0) % 360.0
            arc_from_deb = _angular_diff(lon, deb)
            raw_pinda = PINDA_MAX_YEARS[body] * (0.5 + 0.5 * (arc_from_deb / 180.0))
            pinda_contributions[body] = round(raw_pinda * factor, 2)

    amsa_total = round(sum(amsa_contributions.values()), 2)
    pinda_total = round(sum(pinda_contributions.values()), 2)
    return {
        "amsa_ayu_years": amsa_total,
        "pinda_ayu_years": pinda_total,
        "amsa_breakdown": amsa_contributions,
        "pinda_breakdown": pinda_contributions,
        "note": "Mathematical BPHS Amsa/Pinda Ayu estimates with combustion/debilitation Harana.",
    }


def run(packet: Dict[str, Any]) -> Dict[str, Any]:
    d1 = packet.get("D1") or {}
    d9 = packet.get("D9") or (packet.get("vargas") or {}).get("D9") or {}
    houses = packet.get("houses") or {}
    sav = packet.get("SAV") or {}
    shadbala = packet.get("shadbala") or {}
    lagna_sign = int(d1.get("Lagna", {}).get("sign_num") or 0)
    if not lagna_sign:
        return {"status": "skipped", "reason": "missing Lagna sign_num"}

    trik_report: Dict[str, Any] = {}
    trik_occupants_total = 0
    for h_num in (6, 8, 12):
        h_info = houses.get(str(h_num)) or {}
        s_num = int(h_info.get("sign_num") or 0)
        lord = SIGN_LORDS.get(s_num, "")
        lord_sign = int(d1.get(lord, {}).get("sign_num") or 0)
        lord_house = _house_of_sign(lagna_sign, lord_sign)
        occs = h_info.get("occupants") or []
        trik_occupants_total += len(occs)
        trik_report[f"H{h_num}"] = {
            "sign": h_info.get("sign", ""),
            "lord": lord,
            "lord_placed_in_house": lord_house,
            "occupants": occs,
            "sav_bindus": int(sav.get(str(s_num), 0)) if s_num else 0,
        }

    h2_sign = int((houses.get("2") or {}).get("sign_num") or 0)
    h7_sign = int((houses.get("7") or {}).get("sign_num") or 0)
    badhaka_h = _badhaka_house(lagna_sign)
    badhaka_sign = int((houses.get(str(badhaka_h)) or {}).get("sign_num") or 0)
    maraka_lords = list(dict.fromkeys([SIGN_LORDS.get(h2_sign, ""), SIGN_LORDS.get(h7_sign, "")]))
    badhaka_lord = SIGN_LORDS.get(badhaka_sign, "")

    moon_info = d1.get("Moon") or {}
    moon_sign = int(moon_info.get("sign_num") or 0)
    moon_house = _house_of_sign(lagna_sign, moon_sign)
    moon_occupants = (houses.get(str(moon_house)) or {}).get("occupants") or []
    malefics_with_moon = [p for p in moon_occupants if p in NATURAL_MALEFICS]

    balarishta_flags: List[str] = []
    if moon_house in (6, 8, 12):
        balarishta_flags.append(f"Moon in Trik house ({moon_house}H)")
    if malefics_with_moon:
        balarishta_flags.append(f"Moon conjunct malefics: {', '.join(malefics_with_moon)}")
    if str(moon_info.get("dignity", "")).lower() in ("debilitated", "neecha"):
        balarishta_flags.append("Moon debilitated in D1")

    sun_sign = int((d1.get("Sun") or {}).get("sign_num") or 0)
    vargottama_block = _detect_vargottama(d1, d9)
    vargottama_set = set(vargottama_block["planets"])
    aspect_data = _compute_parashari_aspects_and_yogas(d1, d9, lagna_sign)
    endocrine_glands = _endocrine_gland_audit(d1, lagna_sign, vargottama_set, aspect_data)
    prakriti_block = _compute_tridosha_and_ritu(d1, lagna_sign, moon_sign, sun_sign)
    dasha_clinical = _extract_dasha_clinical_timeline(packet, lagna_sign)

    return {
        "status": "ok",
        "trik_houses": trik_report,
        "trik_occupant_count": trik_occupants_total,
        "maraka_lords": [m for m in maraka_lords if m],
        "badhaka_house": badhaka_h,
        "badhaka_lord": badhaka_lord,
        "balarishta": {
            "flag_count": len(balarishta_flags),
            "flags": balarishta_flags,
        },
        "vargottama": vargottama_block,
        "aspects_and_yogas": aspect_data,
        "endocrine_glands": endocrine_glands,
        "prakriti_dosha": prakriti_block,
        "dasha_clinical": dasha_clinical,
        "ayu_estimates": _compute_ayu_estimates(d1, lagna_sign),
        "ishta_kashta_phala": _compute_ishta_kashta(d1, shadbala),
    }
