"""
plugins/compatibility.py
36-Point Ashtakoota Guna Milan (Varna, Vashya, Tara, Yoni, Graha Maitri, Gana, Bhakoot, Nadi)
with Nadi/Bhakoot cancellation checks and Kuja (Manglik) Dosha evaluation.
Consumes `chart_packet` dictionaries directly (zero duplicate ephemeris calls).
"""
from __future__ import annotations

from typing import Any, Dict, List

NAKSHATRA_SPAN = 360.0 / 27.0

SIGN_LORDS: Dict[int, str] = {
    1: "Mars", 2: "Venus", 3: "Mercury", 4: "Moon",
    5: "Sun", 6: "Mercury", 7: "Venus", 8: "Mars",
    9: "Jupiter", 10: "Saturn", 11: "Saturn", 12: "Jupiter",
}

RASHI_VARNA: Dict[int, int] = {
    4: 4, 8: 4, 12: 4,
    1: 3, 5: 3, 9: 3,
    2: 2, 6: 2, 10: 2,
    3: 1, 7: 1, 11: 1,
}

RASHI_VASHYA: Dict[int, str] = {
    1: "Chatushpada", 2: "Chatushpada", 3: "Dwipada", 4: "Jalachara",
    5: "Vanachara", 6: "Dwipada", 7: "Dwipada", 8: "Keeta",
    9: "Dwipada", 10: "Jalachara", 11: "Dwipada", 12: "Jalachara",
}

NAK_YONI: List[int] = [
    0, 1, 2, 3, 3, 4, 5, 2, 5,
    6, 6, 7, 8, 9, 8, 9, 10, 10,
    4, 11, 12, 11, 13, 0, 13, 7, 1,
]

NAK_GANA: List[int] = [
    0, 1, 2, 1, 0, 1, 0, 0, 2,
    2, 1, 1, 0, 2, 0, 2, 0, 2,
    2, 1, 1, 0, 2, 2, 1, 1, 0,
]

NAK_NADI: List[int] = [
    0, 1, 2, 2, 1, 0, 0, 1, 2,
    0, 1, 2, 2, 1, 0, 0, 1, 2,
    0, 1, 2, 2, 1, 0, 0, 1, 2,
]

NADI_NAMES: Dict[int, str] = {
    0: "Adi (Vata)",
    1: "Madhya (Pitta)",
    2: "Antya (Kapha)",
}

PLANET_FRIENDS: Dict[str, set[str]] = {
    "Sun": {"Moon", "Mars", "Jupiter"},
    "Moon": {"Sun", "Mercury"},
    "Mars": {"Sun", "Moon", "Jupiter"},
    "Mercury": {"Sun", "Venus"},
    "Jupiter": {"Sun", "Moon", "Mars"},
    "Venus": {"Mercury", "Saturn"},
    "Saturn": {"Mercury", "Venus"},
}

PLANET_ENEMIES: Dict[str, set[str]] = {
    "Sun": {"Venus", "Saturn"},
    "Moon": set(),
    "Mars": {"Mercury"},
    "Mercury": {"Moon"},
    "Jupiter": {"Mercury", "Venus"},
    "Venus": {"Sun", "Moon"},
    "Saturn": {"Sun", "Moon", "Mars"},
}


def _rel(p1: str, p2: str) -> str:
    if p1 == p2 or p2 in PLANET_FRIENDS.get(p1, set()):
        return "F"
    if p2 in PLANET_ENEMIES.get(p1, set()):
        return "E"
    return "N"


def _graha_maitri_score(lord1: str, lord2: str) -> float:
    if lord1 == lord2:
        return 5.0
    pair = {_rel(lord1, lord2), _rel(lord2, lord1)}
    if pair == {"F"}:
        return 5.0
    if pair == {"F", "N"}:
        return 4.0
    if pair == {"N"}:
        return 3.0
    if pair == {"F", "E"}:
        return 1.0
    if pair == {"N", "E"}:
        return 0.5
    return 0.0


def evaluate_kuja_dosha(packet: Dict[str, Any]) -> Dict[str, Any]:
    d1 = packet.get("D1") or {}
    mars_sign = int((d1.get("Mars") or {}).get("sign_num") or 0)
    lagna_sign = int((d1.get("Lagna") or {}).get("sign_num") or 0)
    moon_sign = int((d1.get("Moon") or {}).get("sign_num") or 0)
    venus_sign = int((d1.get("Venus") or {}).get("sign_num") or 0)

    if not mars_sign or not lagna_sign:
        return {"present": False, "severity": "Unknown", "triggers": [], "cancellations": []}

    dosha_houses = {1, 2, 4, 7, 8, 12}
    triggers: List[str] = []

    for label, ref_sign in (("Lagna", lagna_sign), ("Moon", moon_sign), ("Venus", venus_sign)):
        if ref_sign:
            h_num = ((mars_sign - ref_sign) % 12) + 1
            if h_num in dosha_houses:
                triggers.append(f"Mars in {h_num}H from {label}")

    cancellations: List[str] = []
    if mars_sign in {1, 8, 10}:
        cancellations.append("Mars in own or exalted sign (Aries/Scorpio/Capricorn)")

    jup_sign = int((d1.get("Jupiter") or {}).get("sign_num") or 0)
    if jup_sign:
        jup_to_mars = ((mars_sign - jup_sign) % 12) + 1
        if jup_to_mars in {1, 5, 7, 9}:
            cancellations.append("Mars conjunct or aspected by Jupiter")

    present = len(triggers) > 0 and len(cancellations) == 0
    severity = (
        "Cancelled"
        if (triggers and cancellations)
        else ("High" if len(triggers) >= 2 else ("Mild" if triggers else "None"))
    )

    return {
        "present": present,
        "severity": severity,
        "triggers": triggers,
        "cancellations": cancellations,
    }


def evaluate_compatibility(primary_packet: Dict[str, Any], partner_packet: Dict[str, Any]) -> Dict[str, Any]:
    p1_moon = (primary_packet.get("D1") or {}).get("Moon") or {}
    p2_moon = (partner_packet.get("D1") or {}).get("Moon") or {}

    lon1 = p1_moon.get("longitude")
    lon2 = p2_moon.get("longitude")
    sign1 = int(p1_moon.get("sign_num") or 0)
    sign2 = int(p2_moon.get("sign_num") or 0)

    if lon1 is None or lon2 is None or not sign1 or not sign2:
        return {"status": "skipped", "reason": "missing Moon longitude or sign in primary/partner packet"}

    nak1 = int((float(lon1) % 360.0) // NAKSHATRA_SPAN)
    nak2 = int((float(lon2) % 360.0) // NAKSHATRA_SPAN)
    pada1 = int(((float(lon1) % NAKSHATRA_SPAN) // (NAKSHATRA_SPAN / 4.0))) + 1
    pada2 = int(((float(lon2) % NAKSHATRA_SPAN) // (NAKSHATRA_SPAN / 4.0))) + 1

    varna_pts = 1.0 if RASHI_VARNA[sign1] >= RASHI_VARNA[sign2] else 0.0

    v1, v2 = RASHI_VASHYA[sign1], RASHI_VASHYA[sign2]
    vashya_pts = 2.0 if v1 == v2 else (1.0 if {v1, v2} <= {"Chatushpada", "Dwipada", "Jalachara"} else 0.5)

    tara_12 = ((nak2 - nak1) % 27) % 9
    tara_21 = ((nak1 - nak2) % 27) % 9
    bad_taras = {2, 4, 6}
    tara_pts = (
        3.0
        if (tara_12 not in bad_taras and tara_21 not in bad_taras)
        else (1.5 if (tara_12 not in bad_taras or tara_21 not in bad_taras) else 0.0)
    )

    yoni_pts = 4.0 if NAK_YONI[nak1] == NAK_YONI[nak2] else 2.0

    lord1, lord2 = SIGN_LORDS[sign1], SIGN_LORDS[sign2]
    maitri_pts = _graha_maitri_score(lord1, lord2)

    g1, g2 = NAK_GANA[nak1], NAK_GANA[nak2]
    if g1 == g2:
        gana_pts = 6.0
    elif {g1, g2} == {0, 1}:
        gana_pts = 5.0
    elif {g1, g2} == {1, 2}:
        gana_pts = 1.0
    else:
        gana_pts = 0.0

    dist_12 = ((sign2 - sign1) % 12) + 1
    bhakoot_dosha = dist_12 in {2, 12, 5, 9, 6, 8}
    bhakoot_cancelled = bhakoot_dosha and (lord1 == lord2 or maitri_pts >= 4.0)
    bhakoot_pts = 7.0 if (not bhakoot_dosha or bhakoot_cancelled) else 0.0

    nadi1, nadi2 = NAK_NADI[nak1], NAK_NADI[nak2]
    nadi_dosha = nadi1 == nadi2
    nadi_cancelled = nadi_dosha and ((sign1 == sign2 and nak1 != nak2) or (nak1 == nak2 and pada1 != pada2))
    nadi_pts = 8.0 if (not nadi_dosha or nadi_cancelled) else 0.0

    total_score = round(
        varna_pts + vashya_pts + tara_pts + yoni_pts + maitri_pts + gana_pts + bhakoot_pts + nadi_pts,
        1,
    )

    if total_score >= 27.0 and not (nadi_dosha and not nadi_cancelled):
        verdict = "Excellent Match"
    elif total_score >= 18.0 and not (nadi_dosha and not nadi_cancelled):
        verdict = "Recommended / Acceptable"
    elif nadi_dosha and not nadi_cancelled:
        verdict = "Caution: Uncancelled Nadi Dosha (Physiological/Genetic Compatibility Review)"
    else:
        verdict = "Below Threshold (<18/36)"

    kuja_primary = evaluate_kuja_dosha(primary_packet)
    kuja_partner = evaluate_kuja_dosha(partner_packet)

    return {
        "status": "ok",
        "partner_name": (partner_packet.get("birth_meta") or {}).get("name", "Partner"),
        "total_score": total_score,
        "max_score": 36.0,
        "verdict": verdict,
        "kootas": {
            "varna": {"score": varna_pts, "max": 1},
            "vashya": {"score": vashya_pts, "max": 2},
            "tara": {"score": tara_pts, "max": 3},
            "yoni": {"score": yoni_pts, "max": 4},
            "graha_maitri": {"score": maitri_pts, "max": 5},
            "gana": {"score": gana_pts, "max": 6},
            "bhakoot": {"score": bhakoot_pts, "max": 7, "dosha": bhakoot_dosha, "cancelled": bhakoot_cancelled},
            "nadi": {
                "score": nadi_pts,
                "max": 8,
                "primary_nadi": NADI_NAMES[nadi1],
                "partner_nadi": NADI_NAMES[nadi2],
                "dosha": nadi_dosha,
                "cancelled": nadi_cancelled,
            },
        },
        "kuja_dosha": {
            "primary": kuja_primary,
            "partner": kuja_partner,
            "balanced": kuja_primary["present"] == kuja_partner["present"],
        },
    }


def run(packet: Dict[str, Any]) -> Dict[str, Any]:
    extra = packet.get("extra") or {}
    partner_pkt = extra.get("partner_packet")
    if not isinstance(partner_pkt, dict):
        return {
            "status": "standby",
            "note": "Pass --partner-dt on CLI or extra.partner_packet to evaluate 36-point Ashtakoota.",
        }
    return evaluate_compatibility(packet, partner_pkt)
