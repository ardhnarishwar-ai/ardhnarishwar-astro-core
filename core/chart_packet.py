"""
core/chart_packet.py
Unified, extensible JSON/dict adapter schema for Ardhnarishwar-Astromedical-OS.
Normalizes `vedic_toolkit` core outputs + optional plugins into a single fault-tolerant packet.
"""
from __future__ import annotations

import copy
import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, List, Optional

SCHEMA_VERSION = "1.0.1"

SIGN_TO_NUM: Dict[str, int] = {
    "aries": 1, "ar": 1, "mesha": 1,
    "taurus": 2, "ta": 2, "vrishabha": 2,
    "gemini": 3, "ge": 3, "mithuna": 3,
    "cancer": 4, "cn": 4, "karka": 4,
    "leo": 5, "le": 5, "simha": 5,
    "virgo": 6, "vi": 6, "kanya": 6,
    "libra": 7, "li": 7, "tula": 7,
    "scorpio": 8, "sc": 8, "vrishchika": 8,
    "sagittarius": 9, "sg": 9, "dhanu": 9,
    "capricorn": 10, "cp": 10, "makara": 10,
    "aquarius": 11, "aq": 11, "kumbha": 11,
    "pisces": 12, "pi": 12, "meena": 12,
}

NUM_TO_SIGN: Dict[int, str] = {
    1: "Aries", 2: "Taurus", 3: "Gemini", 4: "Cancer",
    5: "Leo", 6: "Virgo", 7: "Libra", 8: "Scorpio",
    9: "Sagittarius", 10: "Capricorn", 11: "Aquarius", 12: "Pisces",
}

CANONICAL_BODIES: List[str] = [
    "Lagna", "Sun", "Moon", "Mars", "Mercury",
    "Jupiter", "Venus", "Saturn", "Rahu", "Ketu",
]


def _normalize_sign(val: Any) -> int:
    """Convert sign name, abbreviation, or 1-12 integer into canonical 1-12 Rashi index."""
    if isinstance(val, int) and 1 <= val <= 12:
        return val
    if isinstance(val, str):
        cleaned = val.strip().lower()
        if cleaned.isdigit() and 1 <= int(cleaned) <= 12:
            return int(cleaned)
        if cleaned in SIGN_TO_NUM:
            return SIGN_TO_NUM[cleaned]
    return 0


def _extract_body_map(raw_chart: Dict[str, Any]) -> Dict[str, Dict[str, Any]]:
    """Normalize D1 planetary positions from vedic_toolkit `positions`."""
    raw_positions = raw_chart.get("positions") or raw_chart.get("planets") or {}
    raw_dignities = raw_chart.get("dignities") or {}
    raw_combustion = raw_chart.get("combustion") or {}

    normalized: Dict[str, Dict[str, Any]] = {}
    for body in CANONICAL_BODIES:
        if body == "Lagna":
            entry = raw_positions.get("Lagna") or raw_positions.get("Asc") or raw_positions.get("asc") or {}
        else:
            entry = raw_positions.get(body) or raw_positions.get(body.lower()) or {}

        sign_num = _normalize_sign(entry.get("sign") or entry.get("rashi"))
        if not sign_num and "sign_index" in entry and isinstance(entry["sign_index"], int):
            sign_num = entry["sign_index"] + 1

        lon = float(entry.get("longitude") or 0.0)
        if "degree_in_sign" in entry or "degree" in entry:
            deg = float(entry.get("degree_in_sign") or entry.get("degree") or 0.0)
        elif "degrees" in entry:
            deg = float(entry.get("degrees", 0)) + float(entry.get("minutes", 0)) / 60.0 + float(entry.get("seconds", 0)) / 3600.0
        else:
            deg = lon % 30.0 if lon else 0.0

        if not lon and sign_num:
            lon = (sign_num - 1) * 30.0 + deg

        nak = entry.get("nakshatra")
        nak_name = nak.get("name") if isinstance(nak, dict) else (nak or "")
        pada = nak.get("pada") if isinstance(nak, dict) else entry.get("pada", 0)

        dig_entry = raw_dignities.get(body)
        dignity = dig_entry.get("dignity", "") if isinstance(dig_entry, dict) else str(entry.get("dignity", dig_entry or ""))

        comb_entry = raw_combustion.get(body)
        combust = bool(comb_entry.get("is_combust", False)) if isinstance(comb_entry, dict) else bool(entry.get("combust", False))

        normalized[body] = {
            "sign_num": sign_num,
            "sign": NUM_TO_SIGN.get(sign_num, ""),
            "degree_in_sign": round(deg, 6),
            "longitude": round(lon, 6),
            "nakshatra": nak_name,
            "pada": int(pada or 0),
            "retrograde": bool(entry.get("retrograde", entry.get("is_retrograde", False))),
            "combust": combust,
            "dignity": dignity,
        }
    return normalized


def _extract_vargas(raw_chart: Dict[str, Any], d1_bodies: Dict[str, Dict[str, Any]]) -> Dict[str, Dict[str, int]]:
    """Normalize all divisional charts (D1..D60) into { 'D1': {'Lagna': 2, 'Sun': 12, ...}, ... }."""
    vargas_out: Dict[str, Dict[str, int]] = {
        "D1": {b: info["sign_num"] for b, info in d1_bodies.items() if info["sign_num"]}
    }
    raw_vargas = raw_chart.get("divisional_charts") or raw_chart.get("vargas") or {}
    for v_key, v_data in raw_vargas.items():
        key_str = str(v_key).upper()
        if not key_str.startswith("D"):
            key_str = f"D{key_str}"
        if isinstance(v_data, dict):
            sign_map = v_data.get("signs") if isinstance(v_data.get("signs"), dict) else v_data
            parsed: Dict[str, int] = {}
            for body, val in sign_map.items():
                canon_body = "Lagna" if body in ("Asc", "asc", "Lagna") else body
                s_num = _normalize_sign(val.get("sign") if isinstance(val, dict) else val)
                if s_num:
                    parsed[canon_body] = s_num
            if parsed:
                vargas_out[key_str] = parsed
    return vargas_out


def _extract_ashtakavarga(raw_chart: Dict[str, Any]) -> Dict[str, Any]:
    """Normalize SAV and BAV indexed strictly by Rashi 1-12."""
    raw_av = raw_chart.get("ashtakavarga") or {}
    raw_sav = raw_av.get("SAV") or raw_av.get("sav") or [0] * 12
    sav_by_rashi: Dict[str, int] = {}

    if isinstance(raw_sav, dict):
        for k, v in raw_sav.items():
            s_num = _normalize_sign(k)
            if s_num and isinstance(v, (int, float)):
                sav_by_rashi[str(s_num)] = int(v)
    elif isinstance(raw_sav, (list, tuple)) and len(raw_sav) >= 12:
        for idx in range(12):
            sav_by_rashi[str(idx + 1)] = int(raw_sav[idx])

    for i in range(1, 13):
        sav_by_rashi.setdefault(str(i), 0)

    raw_bav = raw_av.get("BAV") or raw_av.get("bav") or {}
    bav_by_planet: Dict[str, Dict[str, int]] = {}
    if isinstance(raw_bav, dict):
        for planet, scores in raw_bav.items():
            p_map: Dict[str, int] = {}
            if isinstance(scores, dict):
                for k, v in scores.items():
                    s_num = _normalize_sign(k)
                    if s_num and isinstance(v, (int, float)):
                        p_map[str(s_num)] = int(v)
            elif isinstance(scores, (list, tuple)) and len(scores) >= 12:
                for idx in range(12):
                    p_map[str(idx + 1)] = int(scores[idx])
            for i in range(1, 13):
                p_map.setdefault(str(i), 0)
            bav_by_planet[str(planet)] = p_map

    return {"sav": sav_by_rashi, "bav": bav_by_planet}


def _extract_karakas(raw_chart: Dict[str, Any], vargas: Dict[str, Dict[str, int]]) -> Dict[str, Any]:
    """Extract 8 Chara Karakas + Karakamsa (AK in D9) and Swamsha (AK in D1/D9)."""
    raw_ck = raw_chart.get("chara_karakas") or raw_chart.get("karakas") or {}
    chara_karakas: Dict[str, str] = {}
    if isinstance(raw_ck, dict):
        for k, v in raw_ck.items():
            if isinstance(v, dict) and "karaka" in v:
                chara_karakas[str(v["karaka"]).upper()] = str(k)
            else:
                chara_karakas[str(k).upper()] = str(v)

    ak_planet = chara_karakas.get("AK") or chara_karakas.get("ATMAKARAKA") or ""
    d1_ak_sign = vargas.get("D1", {}).get(ak_planet, 0) if ak_planet else 0
    d9_ak_sign = vargas.get("D9", {}).get(ak_planet, 0) if ak_planet else 0

    return {
        "chara_karakas": chara_karakas,
        "karakamsa": {
            "atmakaraka": ak_planet,
            "sign_num": d9_ak_sign,
            "sign": NUM_TO_SIGN.get(d9_ak_sign, ""),
        },
        "swamsha": {
            "atmakaraka": ak_planet,
            "d1_sign_num": d1_ak_sign,
            "d9_sign_num": d9_ak_sign,
        },
    }


def _build_whole_sign_houses(d1_bodies: Dict[str, Dict[str, Any]]) -> Dict[str, Dict[str, Any]]:
    """Compute Whole Sign houses (1..12) from D1 Lagna."""
    lagna_sign = d1_bodies.get("Lagna", {}).get("sign_num", 0)
    houses: Dict[str, Dict[str, Any]] = {}
    for h in range(1, 13):
        sign_num = ((lagna_sign - 1 + (h - 1)) % 12) + 1 if lagna_sign else 0
        occupants = [
            b for b, info in d1_bodies.items()
            if b != "Lagna" and info.get("sign_num") == sign_num and sign_num != 0
        ]
        houses[str(h)] = {
            "house": h,
            "sign_num": sign_num,
            "sign": NUM_TO_SIGN.get(sign_num, ""),
            "occupants": occupants,
        }
    return houses


def build_chart_packet(
    raw_chart: Dict[str, Any],
    *,
    birth_meta: Optional[Dict[str, Any]] = None,
    strengths: Optional[Dict[str, Any]] = None,
    yogas: Optional[Any] = None,
    dasha: Optional[Any] = None,
    plugins: Optional[Dict[str, Any]] = None,
    extra: Optional[Dict[str, Any]] = None,
) -> Dict[str, Any]:
    """Build a canonical, extensible chart packet from `vedic_toolkit.analysis.chart(...)`."""
    d1_bodies = _extract_body_map(raw_chart)
    vargas = _extract_vargas(raw_chart, d1_bodies)
    av = _extract_ashtakavarga(raw_chart)
    karaka_block = _extract_karakas(raw_chart, vargas)
    houses = _build_whole_sign_houses(d1_bodies)

    plugin_defaults: Dict[str, Any] = {
        "kp": {}, "numerology": {}, "prashna": {}, "medical": {}, "svg": {},
    }
    if plugins:
        for k, v in plugins.items():
            plugin_defaults[k] = v

    return {
        "schema_version": SCHEMA_VERSION,
        "generated_at_utc": datetime.now(timezone.utc).isoformat(),
        "birth_meta": birth_meta or raw_chart.get("input") or {},
        "D1": d1_bodies,
        "D9": vargas.get("D9", {}),
        "D10": vargas.get("D10", {}),
        "D12": vargas.get("D12", {}),
        "D24": vargas.get("D24", {}),
        "vargas": vargas,
        "houses": houses,
        "SAV": av["sav"],
        "BAV": av["bav"],
        "chara_karakas": karaka_block["chara_karakas"],
        "karakamsa": karaka_block["karakamsa"],
        "swamsha": karaka_block["swamsha"],
        "panchanga": raw_chart.get("panchanga") or {},
        "shadbala": strengths or raw_chart.get("shadbala") or {},
        "yogas": yogas if yogas is not None else (raw_chart.get("yogas") or []),
        "dasha": dasha if dasha is not None else (raw_chart.get("dasha") or {}),
        "plugins": plugin_defaults,
        "extra": extra or {},
    }


def save_chart_packet(packet: Dict[str, Any], filepath: str | Path) -> Path:
    """Persist chart packet cleanly as UTF-8 JSON."""
    out_path = Path(filepath).expanduser().resolve()
    out_path.parent.mkdir(parents=True, exist_ok=True)
    with out_path.open("w", encoding="utf-8") as f:
        json.dump(packet, f, indent=2, ensure_ascii=False, default=str)
    return out_path


def load_chart_packet(filepath: str | Path) -> Dict[str, Any]:
    """Load and backfill missing optional top-level keys for backward compatibility."""
    in_path = Path(filepath).expanduser().resolve()
    with in_path.open("r", encoding="utf-8") as f:
        data = json.load(f)

    data.setdefault("schema_version", SCHEMA_VERSION)
    data.setdefault("birth_meta", {})
    data.setdefault("D1", {})
    data.setdefault("vargas", {})
    for v_key in ("D9", "D10", "D12", "D24"):
        data.setdefault(v_key, data["vargas"].get(v_key, {}))

    data.setdefault("houses", _build_whole_sign_houses(data["D1"]))
    data.setdefault("SAV", {str(i): 0 for i in range(1, 13)})
    data.setdefault("BAV", {})
    data.setdefault("chara_karakas", {})
    data.setdefault("karakamsa", {"atmakaraka": "", "sign_num": 0, "sign": ""})
    data.setdefault("swamsha", {"atmakaraka": "", "d1_sign_num": 0, "d9_sign_num": 0})
    data.setdefault("panchanga", {})
    data.setdefault("shadbala", {})
    data.setdefault("yogas", [])
    data.setdefault("dasha", {})
    data.setdefault("plugins", {})
    for p_key in ("kp", "numerology", "prashna", "medical", "svg"):
        data["plugins"].setdefault(p_key, {})
    data.setdefault("extra", {})
    return data


def to_tenth_house_input(packet: Dict[str, Any]) -> Dict[str, Any]:
    """Extract a safe view tailored for bphs_houses/tenth_house_bphs.py."""
    pkt = copy.deepcopy(packet)
    houses = pkt.get("houses") or {}
    tenth_house = houses.get("10") or {"house": 10, "sign_num": 0, "sign": "", "occupants": []}
    tenth_sign = str(tenth_house.get("sign_num") or 0)
    sav_map = pkt.get("SAV") or {}

    return {
        "schema_version": pkt.get("schema_version", SCHEMA_VERSION),
        "birth_meta": pkt.get("birth_meta", {}),
        "D1": pkt.get("D1", {}),
        "D9": pkt.get("D9", {}),
        "D10": pkt.get("D10", {}),
        "D24": pkt.get("D24", {}),
        "vargas": pkt.get("vargas", {}),
        "houses": houses,
        "tenth_house": tenth_house,
        "tenth_house_sav": int(sav_map.get(tenth_sign, 0)) if tenth_sign != "0" else 0,
        "SAV": sav_map,
        "BAV": pkt.get("BAV", {}),
        "chara_karakas": pkt.get("chara_karakas", {}),
        "karakamsa": pkt.get("karakamsa", {}),
        "swamsha": pkt.get("swamsha", {}),
        "shadbala": pkt.get("shadbala", {}),
        "yogas": pkt.get("yogas", []),
        "dasha": pkt.get("dasha", {}),
        "plugins": pkt.get("plugins", {}),
        "extra": pkt.get("extra", {}),
    }
