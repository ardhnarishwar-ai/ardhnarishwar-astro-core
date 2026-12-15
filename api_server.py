#!/usr/bin/env python3
"""
api_server.py
Lightweight FastAPI REST Server for Ardhnarishwar-Astromedical-OS (v1.5.0).
Exposes full JSON chart packets, Prashna, Compatibility, Varshaphal, and A4 PDF downloads.
"""

from __future__ import annotations

import re
from pathlib import Path
from typing import Any, Dict, Optional

from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse, HTMLResponse
from pydantic import BaseModel, Field

from bphs_houses import (
    eighth_house_bphs,
    eleventh_house_bphs,
    fifth_house_bphs,
    first_house_bphs,
    fourth_house_bphs,
    ninth_house_bphs,
    second_house_bphs,
    seventh_house_bphs,
    sixth_house_bphs,
    tenth_house_bphs,
    third_house_bphs,
    twelfth_house_bphs,
)
from core import jaimini_extended
from core.chart_packet import build_chart_packet, save_chart_packet
from core.dasha_engine import run_dashas
from core.vedic_toolkit import analysis
from plugins import (
    compatibility,
    kp_system,
    medical_astro,
    muhurta,
    numerology,
    pdf_exporter,
    prashna,
    remedy_engine,
    svg_renderer,
    transit_gochara,
    varshaphal,
    yogas,
    marriage_predictor,
    twelfth_house,
    rahu_ketu_root,
)

ROOT_DIR = Path(__file__).resolve().parent
PACKETS_DIR = ROOT_DIR / "packets"
PACKETS_DIR.mkdir(parents=True, exist_ok=True)

app = FastAPI(
    title="Ardhnarishwar-Astromedical-OS API",
    version="1.5.0",
    description="Unified Vedic, KP, Jaimini, Tajaka & Astromedical REST Engine",
)

HOUSE_MODULES = [
    ("H1", first_house_bphs),
    ("H2", second_house_bphs),
    ("H3", third_house_bphs),
    ("H4", fourth_house_bphs),
    ("H5", fifth_house_bphs),
    ("H6", sixth_house_bphs),
    ("H7", seventh_house_bphs),
    ("H8", eighth_house_bphs),
    ("H9", ninth_house_bphs),
    ("H10", tenth_house_bphs),
    ("H11", eleventh_house_bphs),
    ("H12", twelfth_house_bphs),
]


class ChartRequest(BaseModel):
    name: str = Field(default="Client")
    datetime: str = Field(..., examples=["1990-03-15T10:30:00"])
    timezone: str = Field(default="Asia/Kolkata")
    latitude: float = Field(..., examples=[28.6139])
    longitude: float = Field(..., examples=[77.2090])
    prashna_house: Optional[int] = None
    prashna_text: str = ""
    muhurta_dt: Optional[str] = None
    varshaphal_year: Optional[int] = None
    partner_name: str = "Partner"
    partner_dt: Optional[str] = None
    partner_tz: Optional[str] = None
    partner_lat: Optional[float] = None
    partner_lon: Optional[float] = None
    generate_pdf: bool = False
    lang: str = "en"


def _slugify(value: str) -> str:
    cleaned = re.sub(r"[^a-zA-Z0-9_-]+", "_", value.strip().lower()).strip("_")
    return cleaned or "client"


def _evaluate_all_houses(packet: Dict[str, Any]) -> Dict[str, Any]:
    results: Dict[str, Any] = {}
    for code, mod in HOUSE_MODULES:
        for fn_name in dir(mod):
            if fn_name.startswith("evaluate_"):
                results[code] = getattr(mod, fn_name)(packet)
                break
    return results


@app.get("/", response_class=HTMLResponse)
def serve_console() -> HTMLResponse:
    index_path = ROOT_DIR / "web" / "index.html"
    if not index_path.exists():
        return HTMLResponse("<h1>web/index.html not found</h1>", status_code=404)
    return HTMLResponse(index_path.read_text(encoding="utf-8"))


@app.get("/health")
def health_check() -> Dict[str, str]:
    return {"status": "ok", "engine": "Ardhnarishwar-Astromedical-OS", "version": "1.5.0"}


@app.post("/api/v1/packet")
def create_chart_packet(req: ChartRequest) -> Dict[str, Any]:
    try:
        birth_payload = {
            "datetime": req.datetime,
            "timezone": req.timezone,
            "latitude": req.latitude,
            "longitude": req.longitude,
        }
        raw_chart = analysis.chart(birth_payload)
        packet = build_chart_packet(
            raw_chart,
            birth_meta={"name": req.name, **birth_payload},
        )
        packet["dasha"] = run_dashas(packet)
        packet["plugins"]["kp"] = kp_system.run(packet)
        packet["plugins"]["numerology"] = numerology.run(packet)
        packet["plugins"]["medical"] = medical_astro.run(packet)
        packet["plugins"]["svg"] = svg_renderer.run(packet)
        packet["plugins"]["gochara"] = transit_gochara.run(packet)
        packet["plugins"]["jaimini_extended"] = jaimini_extended.run(packet)
        packet["plugins"]["yogas"] = yogas.run(packet)
        packet["plugins"]["marriage_predictor"] = marriage_predictor.run(packet)
        packet["plugins"]["twelfth_house"] = twelfth_house.run(packet)
        packet["plugins"]["rahu_ketu_root"] = rahu_ketu_root.run(packet)

        if req.prashna_house is not None:
            packet["extra"]["prashna_query"] = {
                "query_house": req.prashna_house,
                "query_text": req.prashna_text,
            }
        packet["plugins"]["prashna"] = prashna.run(packet)

        if req.muhurta_dt:
            packet["extra"]["muhurta_query"] = {
                "muhurta_dt": req.muhurta_dt,
                "timezone": req.timezone,
            }
        packet["plugins"]["muhurta"] = muhurta.run(packet)

        if req.varshaphal_year is not None:
            packet["extra"]["varshaphal_query"] = {"target_year": req.varshaphal_year}
        packet["plugins"]["varshaphal"] = varshaphal.run(packet)

        if req.partner_dt:
            p_payload = {
                "datetime": req.partner_dt,
                "timezone": req.partner_tz or req.timezone,
                "latitude": req.partner_lat if req.partner_lat is not None else req.latitude,
                "longitude": req.partner_lon if req.partner_lon is not None else req.longitude,
            }
            p_raw = analysis.chart(p_payload)
            packet["extra"]["partner_packet"] = build_chart_packet(
                p_raw,
                birth_meta={"name": req.partner_name, **p_payload},
            )
        packet["plugins"]["compatibility"] = compatibility.run(packet)

        packet["extra"]["bphs_houses"] = _evaluate_all_houses(packet)
        packet["plugins"]["remedies"] = remedy_engine.run(packet)

        slug = _slugify(req.name)
        saved_json = save_chart_packet(packet, PACKETS_DIR / f"{slug}_packet.json")
        packet["extra"]["saved_json_path"] = str(saved_json)

        if req.generate_pdf:
            packet["plugins"]["pdf"] = pdf_exporter.run(packet, PACKETS_DIR / f"{slug}_report.pdf", lang=req.lang)

        return packet
    except Exception as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


@app.get("/api/v1/pdf/{slug}")
def download_pdf(slug: str) -> FileResponse:
    safe_slug = _slugify(slug)
    pdf_path = PACKETS_DIR / f"{safe_slug}_report.pdf"
    if not pdf_path.exists():
        raise HTTPException(status_code=404, detail="PDF report not found. Generate with generate_pdf=true first.")
    return FileResponse(path=str(pdf_path), media_type="application/pdf", filename=pdf_path.name)




# --- Tier 2: Overall Life Decoding PDF Routes ---
from pathlib import Path as _T2Path
from fastapi.responses import FileResponse as _T2FileResponse
from pydantic import BaseModel as _T2BaseModel
from plugins.tier2_life_pdf import generate_tier2_life_pdf


class _Tier2Request(_T2BaseModel):
    name: str = "Client"
    datetime: str
    timezone: str = "Asia/Kolkata"
    latitude: float = 28.6139
    longitude: float = 77.2090
    place: str = ""
    lang: str = "hi"
    questions: list[str] = []
    problem_context: str = ""


@app.post("/api/v1/pdf/tier2")
def create_tier2_life_report(req: _Tier2Request):
    base_req = ChartRequest(
        name=req.name,
        datetime=req.datetime,
        timezone=req.timezone,
        latitude=req.latitude,
        longitude=req.longitude,
        lang=req.lang,
        generate_pdf=False,
    )
    pkt = create_chart_packet(base_req)
    pkt.setdefault("meta", {})
    pkt["meta"]["name"] = req.name
    pkt["meta"]["datetime"] = req.datetime
    if req.place:
        pkt["meta"]["place"] = req.place
    out_dir = _T2Path("reports/tier2")
    slug = "".join(ch if ch.isalnum() else "_" for ch in req.name.strip()).strip("_") or "client"
    pdf_file = generate_tier2_life_pdf(
        packet=pkt,
        out_path=out_dir / f"{slug}_tier2_life_decoding.pdf",
        questions=req.questions,
        problem_context=req.problem_context,
    )
    return {
        "status": "ok",
        "report_type": "tier2_overall_life_decoding",
        "pdf_path": str(pdf_file),
    }


@app.get("/api/v1/pdf/tier2/download")
def download_tier2_life_report(name: str = "Client"):
    slug = "".join(ch if ch.isalnum() else "_" for ch in name.strip()).strip("_") or "client"
    pdf_file = _T2Path("reports/tier2") / f"{slug}_tier2_life_decoding.pdf"
    if not pdf_file.exists():
        return {"status": "not_found", "detail": "Generate Tier 2 PDF via POST /api/v1/pdf/tier2 first."}
    return _T2FileResponse(path=str(pdf_file), media_type="application/pdf", filename=pdf_file.name)


if __name__ == "__main__":
    import uvicorn
    uvicorn.run("api_server:app", host="127.0.0.1", port=8000, reload=False)


@app.get("/api/v1/packets")
def list_saved_packets(limit: int = 25):
    packets_dir = Path("packets")
    if not packets_dir.exists():
        return {"packets": []}
    files = sorted(packets_dir.glob("*.json"), key=lambda p: p.stat().st_mtime, reverse=True)[:limit]
    items = []
    for f in files:
        slug = f.stem
        pdf_candidate = packets_dir / f"{slug}_report.pdf"
        items.append({
            "slug": slug,
            "json_file": f.name,
            "pdf_available": pdf_candidate.exists(),
            "pdf_url": f"/api/v1/pdf/{slug}" if pdf_candidate.exists() else None,
        })
    return {"packets": items}
