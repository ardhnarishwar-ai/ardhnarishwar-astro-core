"""
core/dasha_engine.py
Deterministic Vimshottari Dasha (Mahadasha + Antardasha + Active Period)
and Jaimini Shoola Dasha (Medical/Longevity timing) computed directly from `chart_packet`.
"""
from __future__ import annotations

from datetime import datetime, timedelta, timezone
from typing import Any, Dict, List, Optional, Tuple
from zoneinfo import ZoneInfo

VIMSHOTTARI_SEQUENCE: List[Tuple[str, float]] = [
    ("Ketu", 7.0), ("Venus", 20.0), ("Sun", 6.0), ("Moon", 10.0),
    ("Mars", 7.0), ("Rahu", 18.0), ("Jupiter", 16.0), ("Saturn", 19.0), ("Mercury", 17.0),
]
TOTAL_VIMSHOTTARI_YEARS = 120.0
NAKSHATRA_SPAN = 360.0 / 27.0

SIGN_NAMES: Dict[int, str] = {
    1: "Aries", 2: "Taurus", 3: "Gemini", 4: "Cancer",
    5: "Leo", 6: "Virgo", 7: "Libra", 8: "Scorpio",
    9: "Sagittarius", 10: "Capricorn", 11: "Aquarius", 12: "Pisces",
}
SHOOLA_DIRECT_SIGNS = {1, 2, 3, 7, 8, 9}


def _parse_birth_dt(birth_meta: Dict[str, Any]) -> datetime:
    dt_str = str(birth_meta.get("datetime") or "").strip()
    tz_str = str(birth_meta.get("timezone") or "UTC").strip()
    dt = datetime.fromisoformat(dt_str)
    if dt.tzinfo is None:
        dt = dt.replace(tzinfo=ZoneInfo(tz_str) if tz_str else timezone.utc)
    return dt


def _rotated_vimshottari(start_lord: str) -> List[Tuple[str, float]]:
    idx = next(i for i, (lord, _) in enumerate(VIMSHOTTARI_SEQUENCE) if lord == start_lord)
    return VIMSHOTTARI_SEQUENCE[idx:] + VIMSHOTTARI_SEQUENCE[:idx]


def compute_vimshottari(
    moon_lon: float,
    birth_dt: datetime,
    *,
    year_days: float = 365.2425,
    reference_dt: Optional[datetime] = None,
) -> Dict[str, Any]:
    lon = float(moon_lon) % 360.0
    nak_idx = int(lon // NAKSHATRA_SPAN)
    start_lord, start_years = VIMSHOTTARI_SEQUENCE[nak_idx % 9]
    elapsed_in_nak = lon - (nak_idx * NAKSHATRA_SPAN)
    remaining_fraction = max(0.0, 1.0 - (elapsed_in_nak / NAKSHATRA_SPAN))

    ref = reference_dt or datetime.now(birth_dt.tzinfo or timezone.utc)
    if ref.tzinfo is None:
        ref = ref.replace(tzinfo=birth_dt.tzinfo or timezone.utc)

    cursor = birth_dt
    mahadashas: List[Dict[str, Any]] = []
    active_md: Optional[Dict[str, Any]] = None
    active_ad: Optional[Dict[str, Any]] = None

    for idx, (md_lord, md_full_years) in enumerate(_rotated_vimshottari(start_lord)):
        eff_years = md_full_years * remaining_fraction if idx == 0 else md_full_years
        md_start = cursor
        md_end = md_start + timedelta(days=eff_years * year_days)

        full_md_start = md_end - timedelta(days=md_full_years * year_days)
        ad_cursor = full_md_start
        antardashas: List[Dict[str, Any]] = []

        for ad_lord, ad_years in _rotated_vimshottari(md_lord):
            ad_span_years = (md_full_years * ad_years) / TOTAL_VIMSHOTTARI_YEARS
            ad_start_raw = ad_cursor
            ad_end_raw = ad_start_raw + timedelta(days=ad_span_years * year_days)
            ad_cursor = ad_end_raw

            if ad_end_raw <= md_start:
                continue
            ad_start = max(md_start, ad_start_raw)
            ad_end = min(md_end, ad_end_raw)

            ad_entry = {
                "lord": ad_lord,
                "start": ad_start.date().isoformat(),
                "end": ad_end.date().isoformat(),
            }
            antardashas.append(ad_entry)
            if ad_start <= ref < ad_end:
                active_ad = ad_entry

        md_entry = {
            "lord": md_lord,
            "years": round(eff_years, 3),
            "start": md_start.date().isoformat(),
            "end": md_end.date().isoformat(),
            "antardashas": antardashas,
        }
        mahadashas.append(md_entry)
        if md_start <= ref < md_end:
            active_md = {"lord": md_lord, "start": md_entry["start"], "end": md_entry["end"]}
        cursor = md_end

    return {
        "system": "Vimshottari",
        "year_model_days": year_days,
        "birth_balance_lord": start_lord,
        "birth_balance_years": round(start_years * remaining_fraction, 3),
        "active": {
            "as_of": ref.date().isoformat(),
            "mahadasha": active_md or {},
            "antardasha": active_ad or {},
        },
        "mahadashas": mahadashas,
    }


def compute_shoola_dasha(
    lagna_sign: int,
    birth_dt: datetime,
    *,
    year_days: float = 365.2425,
    reference_dt: Optional[datetime] = None,
) -> Dict[str, Any]:
    if not (1 <= lagna_sign <= 12):
        return {"system": "Shoola", "status": "skipped", "reason": "invalid Lagna sign"}

    ref = reference_dt or datetime.now(birth_dt.tzinfo or timezone.utc)
    if ref.tzinfo is None:
        ref = ref.replace(tzinfo=birth_dt.tzinfo or timezone.utc)

    step = 1 if lagna_sign in SHOOLA_DIRECT_SIGNS else -1
    periods: List[Dict[str, Any]] = []
    active_period: Optional[Dict[str, Any]] = None
    cursor = birth_dt

    for i in range(12):
        s_num = ((lagna_sign - 1 + (i * step)) % 12) + 1
        p_start = cursor
        p_end = p_start + timedelta(days=9.0 * year_days)
        entry = {
            "sign_num": s_num,
            "sign": SIGN_NAMES[s_num],
            "years": 9,
            "start": p_start.date().isoformat(),
            "end": p_end.date().isoformat(),
        }
        periods.append(entry)
        if p_start <= ref < p_end:
            active_period = entry
        cursor = p_end

    return {
        "system": "Shoola",
        "direction": "Direct" if step == 1 else "Reverse",
        "active": active_period or {},
        "periods": periods,
    }


def run_dashas(packet: Dict[str, Any], year_days: float = 365.2425) -> Dict[str, Any]:
    d1 = packet.get("D1") or {}
    meta = packet.get("birth_meta") or {}
    moon_lon = (d1.get("Moon") or {}).get("longitude")
    lagna_sign = int((d1.get("Lagna") or {}).get("sign_num") or 0)

    if moon_lon is None or not meta.get("datetime"):
        return {"status": "skipped", "reason": "missing Moon longitude or birth datetime"}

    birth_dt = _parse_birth_dt(meta)
    return {
        "status": "ok",
        "vimshottari": compute_vimshottari(float(moon_lon), birth_dt, year_days=year_days),
        "shoola": compute_shoola_dasha(lagna_sign, birth_dt, year_days=year_days),
    }
