"""
plugins/muhurta.py
Deterministic Offline Muhurta & Daily Panchanga Quality Screener for Ardhnarishwar-Astromedical-OS.
Computes weekday Rahu Kalam, Yamaganda, Gulika Kalam, Abhijit Muhurta, Choghadiya,
plus Tara Bala & Chandra Bala against the native's natal Moon (when present in packet).
"""
from __future__ import annotations

from datetime import datetime, timezone
from typing import Any, Dict, List, Optional, Tuple
from zoneinfo import ZoneInfo

import swisseph as swe

NAKSHATRA_SPAN = 360.0 / 27.0

NAKSHATRA_NAMES: List[str] = [
    "Ashwini", "Bharani", "Krittika", "Rohini", "Mrigashira", "Ardra",
    "Punarvasu", "Pushya", "Ashlesha", "Magha", "Purva Phalguni", "Uttara Phalguni",
    "Hasta", "Chitra", "Swati", "Vishakha", "Anuradha", "Jyeshtha",
    "Mula", "Purva Ashadha", "Uttara Ashadha", "Shravana", "Dhanishta", "Shatabhisha",
    "Purva Bhadrapada", "Uttara Bhadrapada", "Revati",
]

SIGN_NAMES: Dict[int, str] = {
    1: "Aries", 2: "Taurus", 3: "Gemini", 4: "Cancer",
    5: "Leo", 6: "Virgo", 7: "Libra", 8: "Scorpio",
    9: "Sagittarius", 10: "Capricorn", 11: "Aquarius", 12: "Pisces",
}

RAHU_OCTANT: Dict[int, int] = {0: 2, 1: 7, 2: 5, 3: 6, 4: 4, 5: 3, 6: 8}
YAMAGANDA_OCTANT: Dict[int, int] = {0: 4, 1: 3, 2: 2, 3: 1, 4: 7, 5: 6, 6: 5}
GULIKA_OCTANT: Dict[int, int] = {0: 6, 1: 5, 2: 4, 3: 3, 4: 2, 5: 1, 6: 7}

DAY_CHOGHADIYA: Dict[int, List[str]] = {
    0: ["Amrit", "Kaal", "Shubh", "Rog", "Udveg", "Chal", "Labh", "Amrit"],
    1: ["Rog", "Udveg", "Chal", "Labh", "Amrit", "Kaal", "Shubh", "Rog"],
    2: ["Labh", "Amrit", "Kaal", "Shubh", "Rog", "Udveg", "Chal", "Labh"],
    3: ["Shubh", "Rog", "Udveg", "Chal", "Labh", "Amrit", "Kaal", "Shubh"],
    4: ["Chal", "Labh", "Amrit", "Kaal", "Shubh", "Rog", "Udveg", "Chal"],
    5: ["Kaal", "Shubh", "Rog", "Udveg", "Chal", "Labh", "Amrit", "Kaal"],
    6: ["Udveg", "Chal", "Labh", "Amrit", "Kaal", "Shubh", "Rog", "Udveg"],
}

CHOGHADIYA_NATURE: Dict[str, str] = {
    "Amrit": "Auspicious (Best)",
    "Shubh": "Auspicious (Good)",
    "Labh": "Auspicious (Gain)",
    "Chal": "Neutral / Moving",
    "Udveg": "Inauspicious (Stress)",
    "Kaal": "Inauspicious (Loss)",
    "Rog": "Inauspicious (Disease)",
}

TARA_NAMES: Dict[int, Tuple[str, bool]] = {
    1: ("Janma (Birth - Caution)", False),
    2: ("Sampat (Wealth - Favorable)", True),
    3: ("Vipat (Danger - Avoid)", False),
    4: ("Kshema (Well-being - Favorable)", True),
    5: ("Pratyak (Obstacle - Avoid)", False),
    6: ("Sadhaka (Achievement - Favorable)", True),
    7: ("Naidhana (Peril - Avoid)", False),
    8: ("Mitra (Friendly - Favorable)", True),
    9: ("Parama Mitra (Supreme Friend - Favorable)", True),
}

FAVORABLE_CHANDRA_HOUSES = {1, 3, 6, 7, 10, 11}


def _parse_dt(dt_str: Optional[str], tz_str: str) -> datetime:
    tz = ZoneInfo(tz_str) if tz_str else timezone.utc
    if not dt_str:
        return datetime.now(tz)
    dt = datetime.fromisoformat(str(dt_str).strip())
    if dt.tzinfo is None:
        return dt.replace(tzinfo=tz)
    return dt.astimezone(tz)


def _format_window(start_dt: datetime, end_dt: datetime) -> str:
    return f"{start_dt.strftime('%H:%M')} - {end_dt.strftime('%H:%M')}"


def _compute_solar_day_bounds(target_dt: datetime, lat: float, lon: float) -> Tuple[datetime, datetime]:
    local_midnight = target_dt.replace(hour=0, minute=0, second=0, microsecond=0)
    utc_midnight = local_midnight.astimezone(timezone.utc)
    jd_start = swe.julday(
        utc_midnight.year, utc_midnight.month, utc_midnight.day,
        utc_midnight.hour + utc_midnight.minute / 60.0, swe.GREG_CAL,
    )
    geopos = (float(lon), float(lat), 0.0)

    try:
        res_rise, tret_rise = swe.rise_trans(
            jd_start, swe.SUN, swe.CALC_RISE | swe.BIT_DISC_CENTER, geopos, 0.0, 0.0, swe.FLG_SWIEPH
        )
        res_set, tret_set = swe.rise_trans(
            tret_rise[0], swe.SUN, swe.CALC_SET | swe.BIT_DISC_CENTER, geopos, 0.0, 0.0, swe.FLG_SWIEPH
        )
        if res_rise >= 0 and res_set >= 0:
            jd_epoch = 2440587.5
            sunrise_utc = datetime.fromtimestamp((tret_rise[0] - jd_epoch) * 86400.0, tz=timezone.utc)
            sunset_utc = datetime.fromtimestamp((tret_set[0] - jd_epoch) * 86400.0, tz=timezone.utc)
            return sunrise_utc.astimezone(target_dt.tzinfo), sunset_utc.astimezone(target_dt.tzinfo)
    except Exception:
        pass

    return (
        local_midnight.replace(hour=6, minute=0),
        local_midnight.replace(hour=18, minute=0),
    )


def _compute_transit_moon_sidereal(target_dt: datetime) -> Tuple[int, int, float]:
    dt_utc = target_dt.astimezone(timezone.utc)
    hour_dec = dt_utc.hour + dt_utc.minute / 60.0 + dt_utc.second / 3600.0
    jd_ut = swe.julday(dt_utc.year, dt_utc.month, dt_utc.day, hour_dec, swe.GREG_CAL)
    swe.set_sid_mode(swe.SIDM_LAHIRI, 0, 0)
    xx, _ = swe.calc_ut(jd_ut, swe.MOON, swe.FLG_SIDEREAL)
    moon_lon = float(xx[0]) % 360.0
    nak_num = int(moon_lon // NAKSHATRA_SPAN) + 1
    rashi_num = int(moon_lon // 30.0) + 1
    return nak_num, rashi_num, round(moon_lon, 4)


def evaluate_muhurta(
    packet: Dict[str, Any],
    muhurta_dt: Optional[str] = None,
    timezone_str: str = "Asia/Kolkata",
) -> Dict[str, Any]:
    meta = packet.get("birth_meta") or {}
    d1 = packet.get("D1") or {}

    tz_use = str(timezone_str or meta.get("timezone") or "Asia/Kolkata")
    lat = float(meta.get("latitude", 28.6139))
    lon = float(meta.get("longitude", 77.2090))

    target_dt = _parse_dt(muhurta_dt, tz_use)
    weekday = target_dt.weekday()
    weekday_name = target_dt.strftime("%A")

    sunrise, sunset = _compute_solar_day_bounds(target_dt, lat, lon)
    day_duration = sunset - sunrise
    octant_span = day_duration / 8.0

    def octant_bounds(idx_1_based: int) -> Tuple[datetime, datetime]:
        s = sunrise + octant_span * (idx_1_based - 1)
        e = sunrise + octant_span * idx_1_based
        return s, e

    rahu_s, rahu_e = octant_bounds(RAHU_OCTANT[weekday])
    yama_s, yama_e = octant_bounds(YAMAGANDA_OCTANT[weekday])
    guli_s, guli_e = octant_bounds(GULIKA_OCTANT[weekday])

    muhurta_span = day_duration / 15.0
    abhijit_s = sunrise + muhurta_span * 7
    abhijit_e = sunrise + muhurta_span * 8

    choghadiya_name = "Night / Off-Daytime"
    choghadiya_nature = "Check Night Choghadiya"
    if sunrise <= target_dt <= sunset:
        elapsed_sec = (target_dt - sunrise).total_seconds()
        oct_idx = min(7, max(0, int(elapsed_sec // octant_span.total_seconds())))
        choghadiya_name = DAY_CHOGHADIYA[weekday][oct_idx]
        choghadiya_nature = CHOGHADIYA_NATURE[choghadiya_name]

    in_rahu = rahu_s <= target_dt <= rahu_e
    in_yama = yama_s <= target_dt <= yama_e
    in_gulika = guli_s <= target_dt <= guli_e
    in_abhijit = abhijit_s <= target_dt <= abhijit_e and weekday != 2

    t_nak, t_rashi, t_moon_lon = _compute_transit_moon_sidereal(target_dt)
    natal_moon = d1.get("Moon") or {}
    natal_moon_lon = natal_moon.get("longitude")
    natal_moon_sign = int(natal_moon.get("sign_num") or 0)

    tara_info: Dict[str, Any] = {"status": "unavailable (no natal Moon)"}
    chandra_info: Dict[str, Any] = {"status": "unavailable (no natal Moon)"}
    score = 50
    notes: List[str] = []

    if natal_moon_lon is not None:
        n_nak = int((float(natal_moon_lon) % 360.0) // NAKSHATRA_SPAN) + 1
        tara_count = ((t_nak - n_nak) % 27) + 1
        tara_rem = ((tara_count - 1) % 9) + 1
        tara_label, tara_good = TARA_NAMES[tara_rem]
        tara_info = {
            "natal_nakshatra": NAKSHATRA_NAMES[n_nak - 1],
            "transit_nakshatra": NAKSHATRA_NAMES[t_nak - 1],
            "tara_number": tara_rem,
            "tara_name": tara_label,
            "favorable": tara_good,
        }
        if tara_good:
            score += 18
            notes.append(f"Favorable Tara Bala: {tara_label}.")
        else:
            score -= 18
            notes.append(f"Unfavorable Tara Bala: {tara_label}.")

    if natal_moon_sign:
        chandra_house = ((t_rashi - natal_moon_sign) % 12) + 1
        chandra_good = chandra_house in FAVORABLE_CHANDRA_HOUSES
        chandra_info = {
            "natal_moon_sign": SIGN_NAMES.get(natal_moon_sign, ""),
            "transit_moon_sign": SIGN_NAMES.get(t_rashi, ""),
            "house_from_natal_moon": chandra_house,
            "favorable": chandra_good,
        }
        if chandra_house == 8:
            score -= 25
            notes.append("Chandrashtama (Transit Moon 8th from Natal Moon): avoid major surgeries/initiations.")
        elif chandra_good:
            score += 15
            notes.append(f"Favorable Chandra Bala ({chandra_house}th from Natal Moon).")
        else:
            score -= 8
            notes.append(f"Neutral/Mixed Chandra Bala ({chandra_house}th from Natal Moon).")

    if in_rahu:
        score -= 25
        notes.append("Active Rahu Kalam: avoid starting new treatments or remedies.")
    if in_yama:
        score -= 15
        notes.append("Active Yamaganda: avoid critical commencements.")
    if in_gulika:
        score -= 10
        notes.append("Active Gulika Kalam: caution for medical interventions.")
    if in_abhijit:
        score += 20
        notes.append("Active Abhijit Muhurta: universally protective window.")

    if "Best" in choghadiya_nature or "Good" in choghadiya_nature or "Gain" in choghadiya_nature:
        score += 10
    elif "Inauspicious" in choghadiya_nature:
        score -= 12

    final_score = max(0, min(100, score))
    if final_score >= 70:
        verdict = "Auspicious / Recommended"
    elif final_score >= 45:
        verdict = "Moderate / Acceptable with Caution"
    else:
        verdict = "Inauspicious / Defer if Possible"

    return {
        "status": "ok",
        "query_datetime": target_dt.isoformat(),
        "timezone": tz_use,
        "weekday": weekday_name,
        "sunrise": sunrise.strftime("%H:%M:%S"),
        "sunset": sunset.strftime("%H:%M:%S"),
        "windows": {
            "rahu_kalam": _format_window(rahu_s, rahu_e),
            "yamaganda": _format_window(yama_s, yama_e),
            "gulika_kalam": _format_window(guli_s, guli_e),
            "abhijit_muhurta": _format_window(abhijit_s, abhijit_e),
        },
        "active_flags": {
            "in_rahu_kalam": in_rahu,
            "in_yamaganda": in_yama,
            "in_gulika_kalam": in_gulika,
            "in_abhijit_muhurta": in_abhijit,
        },
        "choghadiya": {
            "name": choghadiya_name,
            "nature": choghadiya_nature,
        },
        "transit_moon": {
            "longitude": t_moon_lon,
            "sign": SIGN_NAMES.get(t_rashi, ""),
            "nakshatra": NAKSHATRA_NAMES[t_nak - 1],
        },
        "tara_bala": tara_info,
        "chandra_bala": chandra_info,
        "quality_score": final_score,
        "verdict": verdict,
        "notes": notes,
    }


def run(packet: Dict[str, Any]) -> Dict[str, Any]:
    extra = packet.get("extra") or {}
    m_cfg = extra.get("muhurta_query") if isinstance(extra.get("muhurta_query"), dict) else {}
    meta = packet.get("birth_meta") or {}
    return evaluate_muhurta(
        packet,
        muhurta_dt=m_cfg.get("muhurta_dt"),
        timezone_str=str(m_cfg.get("timezone") or meta.get("timezone") or "Asia/Kolkata"),
    )
