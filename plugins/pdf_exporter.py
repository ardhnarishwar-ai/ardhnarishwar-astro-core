"""
plugins/pdf_exporter.py
Multi-page A4 Client Consultation PDF Report Generator (fpdf2)
for Ardhnarishwar-Astromedical-OS (ardhnarishwar.in).
"""
from __future__ import annotations

from pathlib import Path
from typing import Any, Dict

from fpdf import FPDF


def _safe(text: Any) -> str:
    return str(text if text is not None else "").encode("latin-1", "replace").decode("latin-1")


class AstroPDF(FPDF):
    def header(self) -> None:
        self.set_font("Helvetica", "B", 11)
        self.set_text_color(120, 53, 15)
        self.cell(0, 7, "ARDHNARISHWAR ASTROMEDICAL SOLUTIONS  |  ardhnarishwar.in", align="C", new_x="LMARGIN", new_y="NEXT")
        self.set_draw_color(180, 83, 9)
        self.line(10, 18, 200, 18)
        self.ln(3)

    def footer(self) -> None:
        self.set_y(-13)
        self.set_font("Helvetica", "I", 8)
        self.set_text_color(100, 116, 139)
        self.cell(0, 8, f"Ardhnarishwar-Astromedical-OS  |  Page {self.page_no()}", align="C")

    def section_title(self, title: str) -> None:
        self.ln(2)
        self.set_fill_color(254, 243, 199)
        self.set_text_color(120, 53, 15)
        self.set_font("Helvetica", "B", 10)
        self.cell(0, 7, f"  {_safe(title)}", fill=True, new_x="LMARGIN", new_y="NEXT")
        self.set_text_color(15, 23, 42)
        self.ln(1.5)


def generate_pdf_report(packet: Dict[str, Any], output_path: str | Path) -> Path:
    out_path = Path(output_path).expanduser().resolve()
    out_path.parent.mkdir(parents=True, exist_ok=True)

    meta = packet.get("birth_meta") or {}
    d1 = packet.get("D1") or {}
    sav = packet.get("SAV") or {}
    ck = packet.get("chara_karakas") or {}
    kk = packet.get("karakamsa") or {}
    plugins = packet.get("plugins") or {}
    kp = plugins.get("kp") or {}
    num = plugins.get("numerology") or {}
    med = plugins.get("medical") or {}
    gochara = plugins.get("gochara") or {}
    remedy = plugins.get("remedy") or {}
    prashna_res = plugins.get("prashna") or {}
    dasha = packet.get("dasha") or {}
    bphs_h = (packet.get("extra") or {}).get("bphs_houses") or {}

    pdf = AstroPDF(orientation="P", unit="mm", format="A4")
    pdf.set_auto_page_break(auto=True, margin=15)

    # ================= PAGE 1: NATAL & PLANETARY POSITIONS =================
    pdf.add_page()
    pdf.section_title("1. CLIENT & NATAL PROFILE")
    pdf.set_font("Helvetica", "", 9)
    lagna = d1.get("Lagna") or {}
    for line in [
        f"Name: {meta.get('name', 'Client')}   |   DOB/TOB: {meta.get('datetime', '')} ({meta.get('timezone', '')})",
        f"Coordinates: Lat {meta.get('latitude', '')}, Lon {meta.get('longitude', '')}",
        f"Lagna: {lagna.get('sign', '')} {lagna.get('degree_in_sign', 0.0):.2f} deg   |   Atmakaraka (AK): {ck.get('AK', 'N/A')}   |   Karakamsa (D9): {kk.get('sign', 'N/A')}",
        f"Numerology: Mulank={num.get('psychic_number')} ({num.get('psychic_planet')}), Bhagyank={num.get('destiny_number')} ({num.get('destiny_planet')}), Chaldean Name={num.get('chaldean_name', {}).get('compound')}/{num.get('chaldean_name', {}).get('root')}",
    ]:
        pdf.cell(0, 5.5, _safe(line), new_x="LMARGIN", new_y="NEXT")

    pdf.section_title("2. D1 PLANETARY POSITIONS & KP LORDS")
    pdf.set_font("Helvetica", "B", 8)
    for h_text, w in [("Body", 22), ("Sign", 24), ("Deg", 16), ("Retro", 13), ("Sign Lord", 24), ("Star Lord", 24), ("Sub Lord", 24), ("Sub-Sub", 24)]:
        pdf.cell(w, 6, h_text, border=1, align="C")
    pdf.ln()

    pdf.set_font("Helvetica", "", 8)
    kp_bodies = kp.get("bodies") or {}
    for body in ("Lagna", "Sun", "Moon", "Mars", "Mercury", "Jupiter", "Venus", "Saturn", "Rahu", "Ketu"):
        b_d1 = d1.get(body) or {}
        b_kp = kp_bodies.get(body) or {}
        for val, w in [
            (body, 22), (b_d1.get("sign", ""), 24), (f"{float(b_d1.get('degree_in_sign', 0.0)):.2f}", 16),
            ("R" if b_d1.get("retrograde") else "-", 13), (b_kp.get("sign_lord", ""), 24),
            (b_kp.get("star_lord", ""), 24), (b_kp.get("sub_lord", ""), 24), (b_kp.get("sub_sub_lord", ""), 24),
        ]:
            pdf.cell(w, 5.5, _safe(val), border=1, align="C")
        pdf.ln()

    pdf.section_title("3. SARVASHTAKAVARGA (SAV BY RASHI 1-12)")
    pdf.set_font("Helvetica", "B", 8)
    for s in range(1, 13):
        pdf.cell(15.8, 6, f"R{s}", border=1, align="C")
    pdf.ln()
    pdf.set_font("Helvetica", "", 8)
    for s in range(1, 13):
        pdf.cell(15.8, 6, _safe(sav.get(str(s), 0)), border=1, align="C")
    pdf.ln()

    # ================= PAGE 2: ASTROMEDICAL & KP CUSPS =================
    pdf.add_page()
    pdf.section_title("4. ASTROMEDICAL & AYURVEDIC DIAGNOSTICS")
    pdf.set_font("Helvetica", "", 9)
    prakriti = med.get("prakriti_dosha") or {}
    ayu = med.get("ayu_estimates") or {}
    bal = med.get("balarishta") or {}
    for line in [
        f"Dominant Prakriti: {prakriti.get('dominant', 'N/A')}   |   Scores: {prakriti.get('scores', {})}",
        f"Badhaka: {med.get('badhaka_lord', 'N/A')} ({med.get('badhaka_house', '')}H)   |   Maraka Lords: {', '.join(med.get('maraka_lords', []))}",
        f"Longevity Estimates: Amsa Ayu = {ayu.get('amsa_ayu_years', 'N/A')} yrs   |   Pinda Ayu = {ayu.get('pinda_ayu_years', 'N/A')} yrs",
        f"Balarishta Flags: {', '.join(bal.get('flags') or ['None'])}",
    ]:
        pdf.multi_cell(pdf.epw, 5.5, _safe(line), new_x="LMARGIN", new_y="NEXT")

    pdf.section_title("5. ISHTA & KASHTA PHALA (0-60 SCALE)")
    pdf.set_font("Helvetica", "B", 8)
    for col, w in [("Planet", 28), ("Uccha Bala", 30), ("Cheshta Bala", 30), ("Ishta Phala", 32), ("Kashta Phala", 32), ("Net Score", 30)]:
        pdf.cell(w, 6, col, border=1, align="C")
    pdf.ln()
    pdf.set_font("Helvetica", "", 8)
    for p, vals in (med.get("ishta_kashta_phala") or {}).items():
        for val, w in [
            (p, 28), (vals.get("uccha_bala", ""), 30), (vals.get("cheshta_bala", ""), 30),
            (vals.get("ishta_phala", ""), 32), (vals.get("kashta_phala", ""), 32), (vals.get("net_score", ""), 30),
        ]:
            pdf.cell(w, 5.5, _safe(val), border=1, align="C")
        pdf.ln()

    pdf.section_title("6. KP 12 PLACIDUS HOUSE CUSPS")
    pdf.set_font("Helvetica", "B", 8)
    for col, w in [("Cusp", 18), ("Sign", 28), ("Deg", 18), ("Sign Lord", 30), ("Star Lord", 30), ("Sub Lord", 30), ("Sub-Sub", 30)]:
        pdf.cell(w, 6, col, border=1, align="C")
    pdf.ln()
    pdf.set_font("Helvetica", "", 8)
    cusps = kp.get("cusps") or {}
    for c in range(1, 13):
        cd = cusps.get(str(c)) or {}
        for val, w in [
            (f"C{c}", 18), (cd.get("sign", ""), 28), (f"{float(cd.get('degree_in_sign', 0.0)):.2f}", 18),
            (cd.get("sign_lord", ""), 30), (cd.get("star_lord", ""), 30), (cd.get("sub_lord", ""), 30), (cd.get("sub_sub_lord", ""), 30),
        ]:
            pdf.cell(w, 5.5, _safe(val), border=1, align="C")
        pdf.ln()

    # ================= PAGE 3: VIMSHOTTARI & SHOOLA DASHAS =================
    pdf.add_page()
    pdf.section_title("7. ACTIVE VIMSHOTTARI & SHOOLA DASHA TIMELINE")
    pdf.set_font("Helvetica", "", 9)
    vim = dasha.get("vimshottari") or {}
    shoola = dasha.get("shoola") or {}
    v_act = vim.get("active") or {}
    s_act = shoola.get("active") or {}
    pdf.cell(0, 5.5, _safe(f"Active Vimshottari MD: {(v_act.get('mahadasha') or {}).get('lord', 'N/A')} ({(v_act.get('mahadasha') or {}).get('start', '')} to {(v_act.get('mahadasha') or {}).get('end', '')})"), new_x="LMARGIN", new_y="NEXT")
    pdf.cell(0, 5.5, _safe(f"Active Vimshottari AD: {(v_act.get('antardasha') or {}).get('lord', 'N/A')} ({(v_act.get('antardasha') or {}).get('start', '')} to {(v_act.get('antardasha') or {}).get('end', '')})"), new_x="LMARGIN", new_y="NEXT")
    pdf.cell(0, 5.5, _safe(f"Active Shoola Dasha  : {s_act.get('sign', 'N/A')} ({s_act.get('start', '')} to {s_act.get('end', '')})"), new_x="LMARGIN", new_y="NEXT")
    pdf.ln(2)

    pdf.set_font("Helvetica", "B", 8)
    for col, w in [("Mahadasha Lord", 45), ("Years", 25), ("Start Date", 55), ("End Date", 55)]:
        pdf.cell(w, 6, col, border=1, align="C")
    pdf.ln()
    pdf.set_font("Helvetica", "", 8)
    for md in (vim.get("mahadashas") or [])[:9]:
        for val, w in [(md.get("lord", ""), 45), (md.get("years", ""), 25), (md.get("start", ""), 55), (md.get("end", ""), 55)]:
            pdf.cell(w, 5.5, _safe(val), border=1, align="C")
        pdf.ln()

    # ================= PAGE 4: GOCHARA, REMEDIES, PRASHNA & BPHS =================
    pdf.add_page()
    pdf.section_title("8. LIVE GOCHARA, REMEDIATION & PRASHNA")
    pdf.set_font("Helvetica", "", 8.8)
    for alert in (gochara.get("alerts") or ["No major Sade Sati / Ashtama Shani alert."]):
        pdf.multi_cell(pdf.epw, 5.0, _safe(f"- {alert}"), new_x="LMARGIN", new_y="NEXT")

    prim = remedy.get("primary_remedy") or {}
    if prim:
        pdf.multi_cell(
            pdf.epw,
            5.0,
            _safe(f"- Remedy ({prim.get('lord', '')}): {prim.get('mantra', '')} | Fast: {prim.get('fasting_day', '')}"),
            new_x="LMARGIN",
            new_y="NEXT",
        )
        pdf.multi_cell(
            pdf.epw,
            5.0,
            _safe(f"  Ayurveda Note: {prim.get('ayurveda_note', '')}"),
            new_x="LMARGIN",
            new_y="NEXT",
        )
    for gc in (remedy.get("gemstone_contraindications") or [])[:4]:
        pdf.multi_cell(
            pdf.epw,
            4.8,
            _safe(f"  Caution ({gc.get('planet')} - {gc.get('gemstone')}): {gc.get('reason')}"),
            new_x="LMARGIN",
            new_y="NEXT",
        )

    if prashna_res.get("status") == "ok":
        pdf.multi_cell(
            pdf.epw,
            5.0,
            _safe(f"- Prashna ({prashna_res.get('query_house')}H): {prashna_res.get('verdict')} | KP Sub={prashna_res.get('kp_query_cusp_sub_lord')}"),
            new_x="LMARGIN",
            new_y="NEXT",
        )

    pdf.section_title("9. BPHS HOUSE EVALUATIONS")
    pdf.set_font("Helvetica", "", 8.2)
    for h_key in ("H1", "H2", "H4", "H5", "H6", "H7", "H8", "H10", "H12"):
        h_data = bphs_h.get(h_key) or {}
        if not h_data:
            continue
        pdf.set_font("Helvetica", "B", 8.5)
        pdf.cell(
            0,
            5.5,
            _safe(f"{h_key} ({h_data.get('sign', '')})  |  Lord: {h_data.get('lord', '')} in {h_data.get('lord_d1_house', '')}H  |  SAV: {h_data.get('sav_bindus', 0)}"),
            new_x="LMARGIN",
            new_y="NEXT",
        )
        pdf.set_font("Helvetica", "", 8.0)
        for note in (h_data.get("bphs_notes") or [])[:2]:
            pdf.multi_cell(pdf.epw, 4.6, _safe(f"   * {note}"), new_x="LMARGIN", new_y="NEXT")

    pdf.output(str(out_path))
    return out_path


def run(packet: Dict[str, Any], output_path: str | Path) -> Dict[str, Any]:
    saved = generate_pdf_report(packet, output_path)
    return {"status": "ok", "pdf_path": str(saved)}
