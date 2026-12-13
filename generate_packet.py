#!/usr/bin/env python3
"""
generate_packet.py
1-Command CLI Packet Generator for Ardhnarishwar-Astromedical-OS (Termux ARM64).
Usage:
    python generate_packet.py --name "Client" --dt "1990-03-15T10:30:00" --tz "Asia/Kolkata" --lat 28.6139 --lon 77.2090
"""
from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path
from typing import Any, Dict

ROOT_DIR = Path(__file__).resolve().parent
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

from core.chart_packet import build_chart_packet, save_chart_packet
from core.vedic_toolkit import analysis
from plugins import kp_system, medical_astro, numerology, svg_renderer


def _slugify(value: str) -> str:
    cleaned = re.sub(r"[^a-zA-Z0-9_-]+", "_", value.strip().lower()).strip("_")
    return cleaned or "client"


def _compute_optional_toolkit_modules(birth_payload: Dict[str, Any]) -> Dict[str, Any]:
    """Safely invoke auxiliary `vedic_toolkit` functions (dasha, strengths, yogas) if exposed."""
    extras: Dict[str, Any] = {"dasha": {}, "strengths": {}, "yogas": []}
    try:
        from core.vedic_toolkit import dasha as vt_dasha  # type: ignore
        if hasattr(vt_dasha, "calculate"):
            extras["dasha"] = vt_dasha.calculate(birth_payload, system="vimsottari", depth=2)
        elif hasattr(vt_dasha, "vimsottari"):
            extras["dasha"] = vt_dasha.vimsottari(birth_payload)
    except Exception as exc:
        extras["dasha"] = {"note": f"dasha module fallback: {exc}"}

    try:
        from core.vedic_toolkit import strengths as vt_strengths  # type: ignore
        if hasattr(vt_strengths, "calculate"):
            extras["strengths"] = vt_strengths.calculate(birth_payload)
    except Exception:
        pass

    try:
        from core.vedic_toolkit import yogas as vt_yogas  # type: ignore
        if hasattr(vt_yogas, "evaluate"):
            extras["yogas"] = vt_yogas.evaluate(birth_payload)
    except Exception:
        pass

    return extras


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Generate a unified Ardhnarishwar-Astromedical-OS chart packet."
    )
    parser.add_argument("--name", default="Client", help="Client or native name")
    parser.add_argument("--dt", required=True, help="ISO birth datetime, e.g. 1990-03-15T10:30:00")
    parser.add_argument("--tz", default="Asia/Kolkata", help="IANA timezone string, e.g. Asia/Kolkata")
    parser.add_argument("--lat", type=float, required=True, help="Latitude in decimal degrees (+N)")
    parser.add_argument("--lon", type=float, required=True, help="Longitude in decimal degrees (+E)")
    parser.add_argument("--out", default="", help="Optional custom output JSON path")
    args = parser.parse_args()

    birth_payload: Dict[str, Any] = {
        "datetime": args.dt,
        "timezone": args.tz,
        "latitude": args.lat,
        "longitude": args.lon,
    }
    birth_meta: Dict[str, Any] = {
        "name": args.name,
        "datetime": args.dt,
        "timezone": args.tz,
        "latitude": args.lat,
        "longitude": args.lon,
    }

    raw_chart = analysis.chart(birth_payload)
    aux = _compute_optional_toolkit_modules(birth_payload)

    packet = build_chart_packet(
        raw_chart,
        birth_meta=birth_meta,
        strengths=aux["strengths"] or None,
        yogas=aux["yogas"] or None,
        dasha=aux["dasha"] or None,
    )

    packet["plugins"]["kp"] = kp_system.run(packet)
    packet["plugins"]["numerology"] = numerology.run(packet)
    packet["plugins"]["medical"] = medical_astro.run(packet)
    packet["plugins"]["svg"] = svg_renderer.run(packet)

    out_file = Path(args.out) if args.out else (ROOT_DIR / "packets" / f"{_slugify(args.name)}_packet.json")
    saved_path = save_chart_packet(packet, out_file)

    lagna = packet.get("D1", {}).get("Lagna", {})
    ak = packet.get("chara_karakas", {}).get("AK", "N/A")
    karakamsa = packet.get("karakamsa", {}).get("sign", "N/A")
    kp_sub = packet["plugins"]["kp"].get("lagna_sub_lord", "N/A")
    num = packet["plugins"]["numerology"]
    med = packet["plugins"]["medical"]
    prakriti = med.get("prakriti_dosha", {}).get("dominant", "N/A")
    bal_flags = med.get("balarishta", {}).get("flags") or ["None"]

    print("\n============================================================")
    print(f" ARDHNARISHWAR ASTROMEDICAL PACKET :: {args.name}")
    print("============================================================")
    print(f" Saved JSON      : {saved_path}")
    print(f" Lagna           : {lagna.get('sign', 'N/A')} {lagna.get('degree_in_sign', 0.0):.2f}° ({lagna.get('nakshatra', '')})")
    print(f" Atmakaraka (AK) : {ak} | Karakamsa (D9): {karakamsa}")
    print(f" KP Lagna SubLord: {kp_sub}")
    print(
        f" Numerology      : Mulank={num.get('psychic_number')} ({num.get('psychic_planet')}) | "
        f"Bhagyank={num.get('destiny_number')} ({num.get('destiny_planet')}) | "
        f"Name={num.get('chaldean_name', {}).get('compound')}/{num.get('chaldean_name', {}).get('root')}"
    )
    print(
        f" Medical Profile : Prakriti={prakriti} | Badhaka={med.get('badhaka_lord')} ({med.get('badhaka_house')}H) | "
        f"Maraka={','.join(med.get('maraka_lords', []))}"
    )
    print(f" Balarishta Flags: {'; '.join(bal_flags)}")
    print("------------------------------------------------------------")
    print(packet["plugins"]["svg"].get("ascii_north_indian", ""))
    print("============================================================\n")


if __name__ == "__main__":
    main()
