#!/usr/bin/env python3
"""
generate_packet.py
1-Command CLI Packet & PDF Report Generator for Ardhnarishwar-Astromedical-OS (Termux ARM64).
Usage:
    python generate_packet.py --name "Client" --dt "1990-03-15T10:30:00" --tz "Asia/Kolkata" --lat 28.6139 --lon 77.2090 --pdf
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

from bphs_houses.twelfth_house_bphs import evaluate_twelfth_house
from core.chart_packet import build_chart_packet, save_chart_packet
from core.dasha_engine import run_dashas
from core.vedic_toolkit import analysis
from plugins import kp_system, medical_astro, numerology, pdf_exporter, prashna, svg_renderer


def _slugify(value: str) -> str:
    cleaned = re.sub(r"[^a-zA-Z0-9_-]+", "_", value.strip().lower()).strip("_")
    return cleaned or "client"


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Generate a unified Ardhnarishwar-Astromedical-OS chart packet & optional A4 PDF report."
    )
    parser.add_argument("--name", default="Client", help="Client or native name")
    parser.add_argument("--dt", required=True, help="ISO birth datetime, e.g. 1990-03-15T10:30:00")
    parser.add_argument("--tz", default="Asia/Kolkata", help="IANA timezone string, e.g. Asia/Kolkata")
    parser.add_argument("--lat", type=float, required=True, help="Latitude in decimal degrees (+N)")
    parser.add_argument("--lon", type=float, required=True, help="Longitude in decimal degrees (+E)")
    parser.add_argument("--out", default="", help="Optional custom output JSON path")
    parser.add_argument("--pdf", action="store_true", help="Also generate multi-page A4 client consultation PDF")
    args = parser.parse_args()

    birth_payload: Dict[str, Any] = {
        "datetime": args.dt,
        "timezone": args.tz,
        "latitude": args.lat,
        "longitude": args.lon,
    }
    birth_meta: Dict[str, Any] = {"name": args.name, **birth_payload}

    raw_chart = analysis.chart(birth_payload)
    packet = build_chart_packet(raw_chart, birth_meta=birth_meta)

    # Plugins (Zero duplicate ephemeris)
    packet["plugins"]["kp"] = kp_system.run(packet)
    packet["plugins"]["numerology"] = numerology.run(packet)
    packet["plugins"]["medical"] = medical_astro.run(packet)
    packet["plugins"]["prashna"] = prashna.run(packet)
    packet["plugins"]["svg"] = svg_renderer.run(packet)

    # Deterministic Dashas & BPHS Houses
    packet["dasha"] = run_dashas(packet)
    packet["extra"]["bphs_houses"] = {
        "H12": evaluate_twelfth_house(packet),
    }

    slug = _slugify(args.name)
    out_file = Path(args.out) if args.out else (ROOT_DIR / "packets" / f"{slug}_packet.json")
    saved_path = save_chart_packet(packet, out_file)

    pdf_path = ""
    if args.pdf:
        pdf_out = ROOT_DIR / "packets" / f"{slug}_report.pdf"
        res = pdf_exporter.run(packet, pdf_out)
        pdf_path = res.get("pdf_path", "")

    lagna = packet.get("D1", {}).get("Lagna", {})
    ak = packet.get("chara_karakas", {}).get("AK", "N/A")
    karakamsa = packet.get("karakamsa", {}).get("sign", "N/A")
    kp_sub = packet["plugins"]["kp"].get("lagna_sub_lord", "N/A")
    num = packet["plugins"]["numerology"]
    med = packet["plugins"]["medical"]
    v_act = (packet.get("dasha", {}).get("vimshottari") or {}).get("active") or {}
    md_lord = (v_act.get("mahadasha") or {}).get("lord", "N/A")
    ad_lord = (v_act.get("antardasha") or {}).get("lord", "N/A")
    shoola_sign = ((packet.get("dasha", {}).get("shoola") or {}).get("active") or {}).get("sign", "N/A")

    print("\n============================================================")
    print(f" ARDHNARISHWAR ASTROMEDICAL PACKET :: {args.name}")
    print("============================================================")
    print(f" Saved JSON      : {saved_path}")
    if pdf_path:
        print(f" Saved PDF       : {pdf_path}")
    print(f" Lagna           : {lagna.get('sign', 'N/A')} {lagna.get('degree_in_sign', 0.0):.2f} deg")
    print(f" Atmakaraka (AK) : {ak} | Karakamsa (D9): {karakamsa}")
    print(f" KP Lagna SubLord: {kp_sub}")
    print(f" Active Dasha    : Vimshottari {md_lord}/{ad_lord} | Shoola: {shoola_sign}")
    print(f" Numerology      : Mulank={num.get('psychic_number')} | Bhagyank={num.get('destiny_number')} | Name={num.get('chaldean_name', {}).get('compound')}/{num.get('chaldean_name', {}).get('root')}")
    print(f" Medical Profile : Prakriti={med.get('prakriti_dosha', {}).get('dominant')} | Ayu={med.get('ayu_estimates', {}).get('amsa_ayu_years')}/{med.get('ayu_estimates', {}).get('pinda_ayu_years')} yrs")
    print("------------------------------------------------------------")
    print(packet["plugins"]["svg"].get("ascii_north_indian", ""))
    print("============================================================\n")


if __name__ == "__main__":
    main()
