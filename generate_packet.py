#!/usr/bin/env python3
"""
generate_packet.py
1-Command CLI Packet & PDF Report Generator for Ardhnarishwar-Astromedical-OS (Termux ARM64).
Usage:
    python generate_packet.py --name "Client" --dt "1990-03-15T10:30:00" --tz "Asia/Kolkata" --lat 28.6139 --lon 77.2090 --pdf
"""
from __future__ import annotations

import argparse
import importlib
import re
import sys
from pathlib import Path
from typing import Any, Dict

ROOT_DIR = Path(__file__).resolve().parent
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

if not (ROOT_DIR / "core" / "vedic_toolkit").exists():
    sys.stderr.write(
        "ERROR: `core/vedic_toolkit` is missing. Run `bash setup_core_os.sh` first.\n"
    )
    sys.exit(1)

from core.chart_packet import build_chart_packet, save_chart_packet
from core.dasha_engine import run_dashas
from core import jaimini_extended
from core.vedic_toolkit import analysis
from plugins import varshaphal
from plugins import compatibility, kp_system, medical_astro, muhurta, numerology, pdf_exporter, prashna, remedy_engine, svg_renderer, transit_gochara


def _slugify(value: str) -> str:
    cleaned = re.sub(r"[^a-zA-Z0-9_-]+", "_", value.strip().lower()).strip("_")
    return cleaned or "client"


def _collect_bphs_houses(packet: Dict[str, Any]) -> Dict[str, Any]:
    """Auto-discover and run all 12 BPHS house evaluators when present."""
    house_modules = [
        ("H1", "bphs_houses.first_house_bphs"),
        ("H2", "bphs_houses.second_house_bphs"),
        ("H3", "bphs_houses.third_house_bphs"),
        ("H4", "bphs_houses.fourth_house_bphs"),
        ("H5", "bphs_houses.fifth_house_bphs"),
        ("H6", "bphs_houses.sixth_house_bphs"),
        ("H7", "bphs_houses.seventh_house_bphs"),
        ("H8", "bphs_houses.eighth_house_bphs"),
        ("H9", "bphs_houses.ninth_house_bphs"),
        ("H10", "bphs_houses.tenth_house_bphs"),
        ("H11", "bphs_houses.eleventh_house_bphs"),
        ("H12", "bphs_houses.twelfth_house_bphs"),
    ]
    results: Dict[str, Any] = {}
    for key, mod_name in house_modules:
        try:
            mod = importlib.import_module(mod_name)
            fn = getattr(mod, "evaluate", None)
            if callable(fn):
                res = fn(packet)
                if isinstance(res, dict) and res.get("status") == "ok":
                    results[key] = res
        except Exception:
            continue
    return results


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
    parser.add_argument("--prashna-house", type=int, default=0, help="Optional Prashna query house (1..12)")
    parser.add_argument("--prashna-text", default="", help="Optional Prashna question text")
    parser.add_argument("--varshaphal-year", type=int, default=None, help="Target year for Tajaka Varshaphal solar return")
    parser.add_argument("--muhurta-dt", default="", help="Target ISO datetime for Muhurta screening")
    parser.add_argument("--partner-name", default="Partner", help="Partner name for Ashtakoota matching")
    parser.add_argument("--partner-dt", default="", help="Partner ISO birth datetime for 36-point matching")
    parser.add_argument("--partner-tz", default="", help="Partner IANA timezone (defaults to primary --tz)")
    parser.add_argument("--partner-lat", type=float, default=None, help="Partner latitude (defaults to --lat)")
    parser.add_argument("--partner-lon", type=float, default=None, help="Partner longitude (defaults to --lon)")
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

    if 1 <= args.prashna_house <= 12:
        packet["extra"]["prashna_query"] = {
            "query_house": args.prashna_house,
            "query_text": args.prashna_text,
        }

    # Deterministic Dashas & BPHS Houses first so remedies/PDF see full context
    packet["dasha"] = run_dashas(packet)
    packet["plugins"]["jaimini_extended"] = jaimini_extended.run(packet)
    packet["extra"]["bphs_houses"] = _collect_bphs_houses(packet)

    # Plugins (Zero duplicate ephemeris)
    packet["plugins"]["kp"] = kp_system.run(packet)
    packet["plugins"]["numerology"] = numerology.run(packet)
    packet["plugins"]["medical"] = medical_astro.run(packet)
    packet["plugins"]["prashna"] = prashna.run(packet)
    packet["plugins"]["gochara"] = transit_gochara.run(packet)
    packet["plugins"]["remedy"] = remedy_engine.run(packet)
    packet["plugins"]["svg"] = svg_renderer.run(packet)

    if args.muhurta_dt:
        packet["extra"]["muhurta_query"] = {
            "muhurta_dt": args.muhurta_dt,
            "timezone": args.tz,
        }
    packet["plugins"]["muhurta"] = muhurta.run(packet)
    if args.varshaphal_year is not None:
        packet["extra"]["varshaphal_query"] = {"target_year": args.varshaphal_year}
    packet["plugins"]["varshaphal"] = varshaphal.run(packet)

    if args.partner_dt:
        p_tz = args.partner_tz or args.tz
        p_lat = args.partner_lat if args.partner_lat is not None else args.lat
        p_lon = args.partner_lon if args.partner_lon is not None else args.lon
        partner_raw = analysis.chart({
            "datetime": args.partner_dt,
            "timezone": p_tz,
            "latitude": p_lat,
            "longitude": p_lon,
        })
        packet["extra"]["partner_packet"] = build_chart_packet(
            partner_raw,
            birth_meta={
                "name": args.partner_name,
                "datetime": args.partner_dt,
                "timezone": p_tz,
                "latitude": p_lat,
                "longitude": p_lon,
            },
        )
    packet["plugins"]["compatibility"] = compatibility.run(packet)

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
    rem = packet["plugins"]["remedy"]
    v_act = (packet.get("dasha", {}).get("vimshottari") or {}).get("active") or {}
    md_lord = (v_act.get("mahadasha") or {}).get("lord", "N/A")
    ad_lord = (v_act.get("antardasha") or {}).get("lord", "N/A")
    shoola_sign = ((packet.get("dasha", {}).get("shoola") or {}).get("active") or {}).get("sign", "N/A")
    g_alerts = packet["plugins"]["gochara"].get("alerts") or ["None"]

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
    print(f" Gochara Alerts  : {'; '.join(g_alerts)}")
    print(f" Remedy MD/Fast  : {rem.get('active_mahadasha_lord')} | {rem.get('primary_remedy', {}).get('fasting_day')}")
    print(
        f" Numerology      : Mulank={num.get('psychic_number')} | Bhagyank={num.get('destiny_number')} | "
        f"Name={num.get('chaldean_name', {}).get('compound')}/{num.get('chaldean_name', {}).get('root')}"
    )
    print(
        f" Medical Profile : Prakriti={med.get('prakriti_dosha', {}).get('dominant')} | "
        f"Ayu={med.get('ayu_estimates', {}).get('amsa_ayu_years')}/{med.get('ayu_estimates', {}).get('pinda_ayu_years')} yrs"
    )
    pr_res = packet["plugins"].get("prashna") or {}
    if pr_res.get("status") == "ok":
        print(
            f" Prashna ({pr_res.get('query_house')}H) : Verdict={pr_res.get('verdict')} | "
            f"KP Sub={pr_res.get('kp_query_cusp_sub_lord')} | {(pr_res.get('tajika_analysis') or {}).get('yoga', '')}"
        )
    print("------------------------------------------------------------")
    print(packet["plugins"]["svg"].get("ascii_north_indian", ""))
    print("============================================================\n")


if __name__ == "__main__":
    main()
