"""
plugins/varshaphal.py
Tajaka Varshaphal (Annual Solar Return) Plugin for Ardhnarishwar-Astromedical-OS (v1.4.0).
Computes exact solar return timestamp, Muntha, Varshesha (Year Lord), Mudda Dasha,
and Tajaka Sahams (Punya Saham & Roga Saham).
"""

from __future__ import annotations

from datetime import datetime, timedelta, timezone
from typing import Any, Dict, List, Optional, Tuple
from zoneinfo import ZoneInfo

import swisseph as swe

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

SIGN_LORDS: Dict[int, str] = {
    1: "Mars", 2: "Venus", 3: "Mercury", 4: "Moon",
    5: "Sun", 6: "Mercury", 7: "Venus", 8: "Mars",
    9: "Jupiter", 10: "Saturn", 11: "Saturn", 12: "Jupiter",
}

WEEKDAY_LORDS: Dict[int, str] = {
    0: "Moon",
    1: "Mars",
    2: "Mercury",
    3: "Jupiter",
    4: "Venus",
    5: "Saturn",
    6: "Sun",
}

MUDDA_ORDER: List[Tuple[str, float]] = [
    ("Ketu", 7.0),
    ("Venus", 20.0),
    ("Sun", 6.0),
    ("Moon", 10.0),
    ("Mars", 7.0),
    ("Rahu", 18.0),
    ("Jupiter", 16.0),
    ("Saturn", 19.0),
    ("Mercury", 17.0),
]
NAKSHATRA_SPAN = 360.0 / 27.0


def _norm_sign(val: Any) -> int:
    if isinstance(val, int) and 1 <= val <= 12:
        return val
    return SIGN_TO_NUM.get(str(val or "").strip().lower(), 0)


def _house_dist(from_sign: int, to_sign: int) -> int:
    if not (1 <= from_sign <= 12 and 1 <= to_sign <= 12):
        return 0
    return ((to_sign - from_sign) % 12) + 1


def _find_solar_return_utc(natal_sun_lon: float, approx_utc: datetime) -> datetime:
    swe.set_sid_mode(swe.SIDM_LAHIRI, 0, 0)
    jd = swe.julday(
        approx_utc.year,
        approx_utc.month,
        approx_utc.day,
        approx_utc.hour + approx_utc.minute / 60.0 + approx_utc.second / 3600.0,
        swe.GREG_CAL,
    )
    target = float(natal_sun_lon) % 360.0

    for _ in range(12):
        res, _ = swe.calc_ut(jd, swe.SUN, swe.FLG_SIDEREAL | swe.FLG_SPEED)
        curr_lon = float(res[0]) % 360.0
        speed = float(res[3]) or 0.9856
        diff = (target - curr_lon + 180.0) % 360.0 - 180.0
        if abs(diff) < 1e-6:
            break
        jd += diff / speed

    y, m, d, hr_dec = swe.revjul(jd, swe.GREG_CAL)
    hour = int(hr_dec)
    rem_min = (hr_dec - hour) * 60.0
    minute = int(rem_min)
    second = int(round((rem_min - minute) * 60.0))
    if second >= 60:
        second = 0
        minute += 1
    if minute >= 60:
        minute = 0
        hour += 1
    return datetime(y, m, d, hour % 24, minute, second, tzinfo=timezone.utc)


def _compute_mudda_dasha(
    moon_lon: float,
    sr_local: datetime,
    year_days: float = 365.2425,
) -> List[Dict[str, Any]]:
    lon = float(moon_lon) % 360.0
    nak_idx = int(lon // NAKSHATRA_SPAN)
    start_lord, _ = MUDDA_ORDER[nak_idx % 9]
    offset = lon - (nak_idx * NAKSHATRA_SPAN)
    rem_frac = max(0.0, 1.0 - (offset / NAKSHATRA_SPAN))

    idx = next(i for i, (lord, _) in enumerate(MUDDA_ORDER) if lord == start_lord)
    rotated = MUDDA_ORDER[idx:] + MUDDA_ORDER[:idx]

    cursor = sr_local
    periods: List[Dict[str, Any]] = []
    for i, (lord, vim_yrs) in enumerate(rotated):
        base_days = (vim_yrs / 120.0) * year_days
        span_days = base_days * rem_frac if i == 0 else base_days
        p_end = cursor + timedelta(days=span_days)
        periods.append({
            "lord": lord,
            "days": round(span_days, 1),
            "start": cursor.date().isoformat(),
            "end": p_end.date().isoformat(),
        })
        cursor = p_end
    return periods


def _compute_saham(a_lon: float, b_lon: float, c_lon: float) -> Dict[str, Any]:
    lon = (float(a_lon) - float(b_lon) + float(c_lon)) % 360.0
    s_num = int(lon // 30.0) + 1
    return {
        "longitude": round(lon, 4),
        "degree_in_sign": round(lon % 30.0, 2),
        "sign_num": s_num,
        "sign": SIGN_NAMES[s_num],
        "lord": SIGN_LORDS[s_num],
    }


def evaluate_varshaphal(
    packet: Dict[str, Any],
    target_year: Optional[int] = None,
) -> Dict[str, Any]:
    d1 = packet.get("D1") or {}
    meta = packet.get("birth_meta") or {}

    dt_str = str(meta.get("datetime") or "").strip()
    tz_str = str(meta.get("timezone") or "Asia/Kolkata").strip()
    lat = float(meta.get("latitude", 28.6139))
    lon = float(meta.get("longitude", 77.2090))

    natal_lagna_sign = int((d1.get("Lagna") or {}).get("sign_num") or 0)
    natal_sun_lon = (d1.get("Sun") or {}).get("longitude")

    if not dt_str or not natal_lagna_sign or natal_sun_lon is None:
        return {"status": "skipped", "reason": "missing birth datetime, Lagna, or Sun longitude"}

    birth_dt = datetime.fromisoformat(dt_str)
    tz = ZoneInfo(tz_str) if tz_str else timezone.utc
    if birth_dt.tzinfo is None:
        birth_dt = birth_dt.replace(tzinfo=tz)

    yr = int(target_year) if target_year is not None else datetime.now(tz).year
    completed_years = max(0, yr - birth_dt.year)

    muntha_sign = ((natal_lagna_sign - 1 + completed_years) % 12) + 1
    muntha_lord = SIGN_LORDS[muntha_sign]

    approx_sr_local = birth_dt.replace(year=yr, day=min(birth_dt.day, 28))
    sr_utc = _find_solar_return_utc(float(natal_sun_lon), approx_sr_local.astimezone(timezone.utc))
    sr_local = sr_utc.astimezone(tz)

    raw_sr = analysis.chart({
        "datetime": sr_local.isoformat(),
        "timezone": tz_str,
        "latitude": lat,
        "longitude": lon,
    })
    sr_pos = raw_sr.get("positions") or {}

    sr_lagna_pos = sr_pos.get("Lagna") or {}
    sr_lagna_sign = _norm_sign(sr_lagna_pos.get("sign")) or natal_lagna_sign
    sr_lagna_lon = float(sr_lagna_pos.get("longitude") or ((sr_lagna_sign - 1) * 30.0))

    sr_sun_pos = sr_pos.get("Sun") or {}
    sr_sun_lon = float(sr_sun_pos.get("longitude") or natal_sun_lon)
    sr_sun_sign = _norm_sign(sr_sun_pos.get("sign"))

    sr_moon_pos = sr_pos.get("Moon") or {}
    sr_moon_lon = float(sr_moon_pos.get("longitude") or 0.0)

    sr_sat_pos = sr_pos.get("Saturn") or {}
    sr_sat_lon = float(sr_sat_pos.get("longitude") or 0.0)

    muntha_house_in_sr = _house_dist(sr_lagna_sign, muntha_sign)

    is_day_birth = _house_dist(sr_lagna_sign, sr_sun_sign) in {7, 8, 9, 10, 11, 12}
    weekday_lord = WEEKDAY_LORDS[sr_local.weekday()]
    sr_lagna_lord = SIGN_LORDS[sr_lagna_sign]
    natal_lagna_lord = SIGN_LORDS[natal_lagna_sign]

    candidates = [muntha_lord, sr_lagna_lord, natal_lagna_lord, weekday_lord]
    varshesha = sr_lagna_lord
    for cand in candidates:
        c_sign = _norm_sign((sr_pos.get(cand) or {}).get("sign"))
        if c_sign and _house_dist(sr_lagna_sign, c_sign) in {1, 3, 4, 5, 7, 9, 10, 11}:
            varshesha = cand
            break

    if is_day_birth:
        punya_saham = _compute_saham(sr_moon_lon, sr_sun_lon, sr_lagna_lon)
        roga_saham = _compute_saham(sr_lagna_lon, sr_moon_lon, sr_lagna_lon)
    else:
        punya_saham = _compute_saham(sr_sun_lon, sr_moon_lon, sr_lagna_lon)
        roga_saham = _compute_saham(sr_moon_lon, sr_sun_lon, sr_lagna_lon)

    roga_saturn_saham = _compute_saham(sr_sat_lon, sr_moon_lon, sr_lagna_lon)
    mudda = _compute_mudda_dasha(sr_moon_lon, sr_local)

    return {
        "status": "ok",
        "target_year": yr,
        "completed_years": completed_years,
        "solar_return_datetime": sr_local.isoformat(),
        "is_day_return": is_day_birth,
        "varsha_lagna": {
            "sign_num": sr_lagna_sign,
            "sign": SIGN_NAMES[sr_lagna_sign],
            "lord": sr_lagna_lord,
        },
        "muntha": {
            "sign_num": muntha_sign,
            "sign": SIGN_NAMES[muntha_sign],
            "lord": muntha_lord,
            "placed_in_varsha_house": muntha_house_in_sr,
            "favorable_placement": muntha_house_in_sr in {1, 2, 3, 5, 9, 10, 11},
        },
        "varshesha_year_lord": varshesha,
        "sahams": {
            "punya_saham": punya_saham,
            "roga_saham": roga_saham,
            "roga_saturn_saham": roga_saturn_saham,
        },
        "mudda_dasha": mudda,
    }


def run(packet: Dict[str, Any]) -> Dict[str, Any]:
    extra = packet.get("extra") or {}
    v_cfg = extra.get("varshaphal_query") if isinstance(extra.get("varshaphal_query"), dict) else {}
    target_year = v_cfg.get("target_year")
    return evaluate_varshaphal(packet, target_year=target_year)
