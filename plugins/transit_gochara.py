"""
plugins/transit_gochara.py
Live Gochara (Transit) & Natal Ashtakavarga (BAV) Overlay for Ardhnarishwar-Astromedical-OS.
Evaluates planetary transits from Natal Moon (Chandra Lagna) and Natal Lagna,
flagging Sade Sati, Ashtama Shani, Jupiter Gochara, and BAV transit strength (0-8 bindus).
"""
from __future__ import annotations

from datetime import datetime
from typing import Any, Dict, List, Optional

from core.vedic_toolkit import analysis

SIGN_NAMES: Dict[int, str] = {
    1: "Aries", 2: "Taurus", 3: "Gemini", 4: "Cancer",
    5: "Leo", 6: "Virgo", 7: "Libra", 8: "Scorpio",
    9: "Sagittarius", 10: "Capricorn", 11: "Aquarius", 12: "Pisces",
}

SIGN_TO_NUM: Dict[str, int] = {
    "aries": 1, "ar": 1, "taurus": 2, "ta": 2, "gemini": 3, "ge": 3,
    "cancer": 4, "cn": 4, "leo": 5, "le": 5, "virgo": 6, "vi": 6,
    "libra": 7, "li": 7, "scorpio": 8, "sc": 8, "sagittarius": 9, "sg": 9,
    "capricorn": 10, "cp": 10, "aquarius": 11, "aq": 11, "pisces": 12, "pi": 12,
}

FAVORABLE_FROM_MOON: Dict[str, set[int]] = {
    "Sun": {3, 6, 10, 11},
    "Moon": {1, 3, 6, 7, 10, 11},
    "Mars": {3, 6, 11},
    "Mercury": {2, 4, 6, 8, 10, 11},
    "Jupiter": {2, 5, 7, 9, 11},
    "Venus": {1, 2, 3, 4, 5, 8, 9, 11, 12},
    "Saturn": {3, 6, 11},
    "Rahu": {3, 6, 10, 11},
    "Ketu": {3, 6, 10, 11},
}

TRANSIT_BODIES: List[str] = [
    "Sun", "Moon", "Mars", "Mercury", "Jupiter", "Venus", "Saturn", "Rahu", "Ketu"
]


def _norm_sign(val: Any) -> int:
    if isinstance(val, int) and 1 <= val <= 12:
        return val
    return SIGN_TO_NUM.get(str(val or "").strip().lower(), 0)


def _house_dist(from_sign: int, to_sign: int) -> int:
    if not (1 <= from_sign <= 12 and 1 <= to_sign <= 12):
        return 0
    return ((to_sign - from_sign) % 12) + 1


def evaluate_gochara(
    packet: Dict[str, Any],
    *,
    transit_dt: Optional[str] = None,
    timezone_str: Optional[str] = None,
    latitude: Optional[float] = None,
    longitude: Optional[float] = None,
) -> Dict[str, Any]:
    d1 = packet.get("D1") or {}
    bav = packet.get("BAV") or {}
    meta = packet.get("birth_meta") or {}

    natal_lagna = int((d1.get("Lagna") or {}).get("sign_num") or 0)
    natal_moon = int((d1.get("Moon") or {}).get("sign_num") or 0)
    if not natal_lagna or not natal_moon:
        return {"status": "skipped", "reason": "missing natal Lagna or Moon sign"}

    dt_iso = transit_dt or datetime.now().strftime("%Y-%m-%dT%H:%M:%S")
    tz_use = str(timezone_str or meta.get("timezone") or "Asia/Kolkata")
    lat_use = float(latitude if latitude is not None else meta.get("latitude", 28.6139))
    lon_use = float(longitude if longitude is not None else meta.get("longitude", 77.2090))

    raw_t = analysis.chart({
        "datetime": dt_iso,
        "timezone": tz_use,
        "latitude": lat_use,
        "longitude": lon_use,
    })
    t_positions = raw_t.get("positions") or {}

    planet_transits: Dict[str, Any] = {}
    alerts: List[str] = []

    for body in TRANSIT_BODIES:
        pos = t_positions.get(body) or {}
        t_sign = _norm_sign(pos.get("sign"))
        if not t_sign:
            continue
        from_moon = _house_dist(natal_moon, t_sign)
        from_lagna = _house_dist(natal_lagna, t_sign)
        favorable = from_moon in FAVORABLE_FROM_MOON.get(body, set())

        lon_val = float(pos.get("longitude") or 0.0)
        deg_in_sign = float(pos.get("degree_in_sign") or (lon_val % 30.0))

        p_bav = bav.get(body) or bav.get(body.lower()) or {}
        bav_score = int(p_bav.get(str(t_sign), -1)) if isinstance(p_bav, dict) else -1

        planet_transits[body] = {
            "transit_sign_num": t_sign,
            "transit_sign": SIGN_NAMES[t_sign],
            "degree_in_sign": round(deg_in_sign, 2),
            "retrograde": bool(pos.get("retrograde", False)),
            "house_from_moon": from_moon,
            "house_from_lagna": from_lagna,
            "classical_favorable": favorable,
            "natal_bav_bindus": bav_score if bav_score >= 0 else None,
        }

    sat_t = planet_transits.get("Saturn") or {}
    sat_from_moon = sat_t.get("house_from_moon", 0)
    sade_sati_phase = "None"
    if sat_from_moon == 12:
        sade_sati_phase = "1st Phase (Rising - 12th from Moon)"
        alerts.append(f"Sade Sati {sade_sati_phase}: monitor sleep, expenses, and mental stress.")
    elif sat_from_moon == 1:
        sade_sati_phase = "2nd Phase (Peak - Over Natal Moon)"
        alerts.append(f"Sade Sati {sade_sati_phase}: peak emotional/physical pressure; prioritize grounding.")
    elif sat_from_moon == 2:
        sade_sati_phase = "3rd Phase (Setting - 2nd from Moon)"
        alerts.append(f"Sade Sati {sade_sati_phase}: watch diet, throat/teeth, and family responsibilities.")

    ashtama_shani = sat_from_moon == 8
    if ashtama_shani:
        alerts.append("Ashtama Shani (Saturn 8th from Moon): chronic fatigue/obstruction caution.")

    kantaka_shani = sat_from_moon in {4, 7, 10}
    if kantaka_shani:
        alerts.append(f"Kantaka Shani (Saturn {sat_from_moon}th from Moon): structural effort required.")

    jup_t = planet_transits.get("Jupiter") or {}
    jup_from_moon = jup_t.get("house_from_moon", 0)
    if jup_from_moon in {2, 5, 7, 9, 11}:
        alerts.append(f"Favorable Jupiter Gochara ({jup_from_moon}th from Moon): protective grace & recovery support.")
    elif jup_from_moon in {6, 8, 12}:
        alerts.append(f"Jupiter in Dusthana ({jup_from_moon}th from Moon): watch liver/metabolic load.")

    return {
        "status": "ok",
        "transit_datetime": dt_iso,
        "sade_sati": {
            "active": sade_sati_phase != "None",
            "phase": sade_sati_phase,
        },
        "ashtama_shani": ashtama_shani,
        "kantaka_shani": kantaka_shani,
        "alerts": alerts,
        "planets": planet_transits,
    }


def run(packet: Dict[str, Any]) -> Dict[str, Any]:
    extra = packet.get("extra") or {}
    t_cfg = extra.get("transit_query") if isinstance(extra.get("transit_query"), dict) else {}
    return evaluate_gochara(
        packet,
        transit_dt=t_cfg.get("transit_dt"),
        timezone_str=t_cfg.get("timezone"),
        latitude=t_cfg.get("latitude"),
        longitude=t_cfg.get("longitude"),
    )
