#!/usr/bin/env python3
"""
plugins/tier2_life_pdf.py
Dedicated Tier 2 ("Overall Life Decoding") PDF Generator for
Ardhnarishwar Astromedical Solutions (https://www.ardhnarishwar.in/).

Separate from the Medical Astrology PDF, this module renders:
1. Core Life Blueprint & Rahu-Ketu Nodal Polarity
2. Dhan (Wealth, Outflow & Reserve Protection)
3. Karma (Career Direction & Authority)
4. Marriage & Partnerships
5. Videsh (Foreign Travel / Relocation — Kab & Kaise)
6. Vimshottari Mahadasha / Antardasha (MD/AD) Timeline
7. Question-Modulated Explanations & Root Grounding Anchors
"""

from __future__ import annotations

import re
from pathlib import Path
from typing import Any, Dict, List, Optional

try:
    from fpdf import FPDF
except ImportError:  # pragma: no cover
    FPDF = None  # type: ignore


def _safe(text: Any) -> str:
    s = str(text or "")
    s = (
        s.replace("\u2014", "-")
        .replace("\u2013", "-")
        .replace("\u2019", "'")
        .replace("\u201c", '"')
        .replace("\u201d", '"')
        .replace("\u2022", "*")
        .replace("\u2192", "->")
    )
    return s.encode("latin-1", errors="replace").decode("latin-1")


class _Tier2PDF(FPDF):
    def __init__(self, client_name: str, brand_title: str) -> None:
        super().__init__(orientation="P", unit="mm", format="A4")
        self.client_name = client_name
        self.brand_title = brand_title
        self.set_auto_page_break(auto=True, margin=14)
        self.epw = self.w - self.l_margin - self.r_margin

    def header(self) -> None:
        self.set_font("Helvetica", "B", 8.5)
        self.set_text_color(110, 75, 20)
        self.cell(
            0,
            6,
            _safe(f"{self.brand_title} | Tier 2 Overall Life Decoding — {self.client_name}"),
            new_x="LMARGIN",
            new_y="NEXT",
            align="R",
        )
        self.set_draw_color(195, 155, 75)
        self.line(self.l_margin, self.get_y(), self.w - self.r_margin, self.get_y())
        self.ln(3)
        self.set_text_color(20, 20, 20)

    def footer(self) -> None:
        self.set_y(-11)
        self.set_font("Helvetica", "I", 7.5)
        self.set_text_color(100, 100, 100)
        self.cell(
            0,
            6,
            _safe("ardhnarishwar.in — Tier 2 Life Decoding (Dhan, Karma, Marriage, Videsh & MD/AD) | Page " + str(self.page_no())),
            align="C",
        )
        self.set_text_color(20, 20, 20)

    def section_heading(self, title: str) -> None:
        if self.get_y() > 248:
            self.add_page()
        self.set_fill_color(248, 241, 224)
        self.set_text_color(85, 52, 10)
        self.set_font("Helvetica", "B", 10)
        self.multi_cell(self.epw, 6.2, _safe(title), fill=True, new_x="LMARGIN", new_y="NEXT")
        self.ln(1.5)
        self.set_text_color(20, 20, 20)

    def body_bullet(self, text: str, bold_prefix: str = "") -> None:
        if self.get_y() > 262:
            self.add_page()
        self.set_font("Helvetica", "", 8.6)
        prefix = f"{bold_prefix}: " if bold_prefix else ""
        self.multi_cell(self.epw, 4.7, _safe(f"* {prefix}{text}"), new_x="LMARGIN", new_y="NEXT")


def _extract_md_ad_rows(packet: Dict[str, Any]) -> List[Dict[str, str]]:
    dasha = packet.get("dasha") or {}
    rows: List[Dict[str, str]] = []

    def _add(md: Any, ad: Any, period: Any = "", note: Any = "") -> None:
        m_str = str(md or "").strip()
        a_str = str(ad or "").strip()
        p_str = str(period or "").strip()
        n_str = str(note or "").strip()
        if m_str or a_str or p_str:
            rows.append({"md": m_str, "ad": a_str, "period": p_str, "note": n_str})

    if isinstance(dasha, dict):
        cur = dasha.get("current") or dasha.get("active") or dasha.get("current_dasha") or {}
        if isinstance(cur, dict):
            _add(
                cur.get("mahadasha") or cur.get("md") or dasha.get("mahadasha"),
                cur.get("antardasha") or cur.get("ad") or dasha.get("antardasha"),
                cur.get("period") or cur.get("end_date") or cur.get("to") or "",
                "Active MD / AD Window",
            )
        elif dasha.get("mahadasha") or dasha.get("antardasha"):
            _add(dasha.get("mahadasha"), dasha.get("antardasha"), "", "Active MD / AD Window")

        for list_key in ("periods", "timeline", "upcoming", "antardashas", "bhuktis"):
            items = dasha.get(list_key)
            if isinstance(items, list):
                for item in items[:8]:
                    if isinstance(item, dict):
                        _add(
                            item.get("mahadasha") or item.get("md") or cur.get("mahadasha") if isinstance(cur, dict) else item.get("md"),
                            item.get("antardasha") or item.get("ad") or item.get("lord"),
                            item.get("period") or item.get("range") or f"{item.get('start', '')} - {item.get('end', '')}".strip(" -"),
                            item.get("note") or item.get("theme") or "",
                        )

        vim = dasha.get("vimshottari")
        if isinstance(vim, dict):
            vcur = vim.get("current") or vim.get("active") or {}
            if isinstance(vcur, dict) and not rows:
                _add(
                    vcur.get("mahadasha") or vcur.get("md"),
                    vcur.get("antardasha") or vcur.get("ad"),
                    vcur.get("period") or "",
                    "Active Vimshottari Window",
                )
            for list_key in ("periods", "timeline", "upcoming", "bhuktis"):
                items = vim.get(list_key)
                if isinstance(items, list):
                    for item in items[:8]:
                        if isinstance(item, dict):
                            _add(
                                item.get("mahadasha") or item.get("md"),
                                item.get("antardasha") or item.get("ad") or item.get("lord"),
                                item.get("period") or item.get("range") or "",
                                item.get("note") or "",
                            )

    if not rows:
        rk_t = ((packet.get("plugins") or {}).get("rahu_ketu_root") or {}).get("module_4_timing_gochara") or {}
        vy_t = ((packet.get("plugins") or {}).get("twelfth_house") or {}).get("module_4_timing") or {}
        md_val = rk_t.get("current_mahadasha") or vy_t.get("current_mahadasha") or ""
        ad_val = rk_t.get("current_antardasha") or vy_t.get("current_antardasha") or ""
        if md_val or ad_val:
            _add(md_val, ad_val, "Current Cycle", "Derived from active dasha context")

    return rows


def build_tier2_narrative_payload(
    packet: Dict[str, Any],
    questions: Optional[List[str]] = None,
    problem_context: str = "",
) -> Dict[str, Any]:
    """
    Constructs Tier 2 overall life decoding sections (Dhan, Karma, Marriage,
    Videsh kab & kaise, MD/AD timeline) with question/problem modulation.
    """
    plugins = packet.get("plugins") or {}
    mar = plugins.get("marriage_predictor") or {}
    vy = plugins.get("twelfth_house") or {}
    rk = plugins.get("rahu_ketu_root") or {}
    yogas_data = plugins.get("yogas") or {}

    mar_sum = mar.get("summary") or {}
    vy_sum = vy.get("summary") or {}
    rk_sum = rk.get("summary") or {}

    vy_m1 = vy.get("module_1_d1_vyaya") or {}
    vy_m3 = vy.get("module_3_padas_al_a12") or {}
    vy_m4 = vy.get("module_4_timing") or {}
    vy_m5 = vy.get("module_5_yogas_bhanga") or {}
    vy_m6 = vy.get("module_6_av_gochara") or {}

    rk_m1 = rk.get("module_1_core_polarity") or {}
    rk_m2 = rk.get("module_2_axis_organ_reactions") or {}
    rk_m4 = rk.get("module_4_timing_gochara") or {}
    rk_m5 = rk.get("module_5_yogas_shanti") or {}
    rk_m6 = rk.get("module_6_astromedical_human") or {}

    # 1. Core Life Blueprint
    axis_name = rk_sum.get("axis") or rk_m2.get("nodal_axis_name") or "Primary Nodal Axis"
    rahu_pos = rk_sum.get("rahu_position") or "Rahu"
    ketu_pos = rk_sum.get("ketu_position") or "Ketu"
    base_human_note = rk_m6.get("human_narrative") or (
        f"Your core polarity runs across {axis_name} ({rahu_pos} / {ketu_pos}). "
        "Anchor daily habits internally and treat external friction as passing weather."
    )
    external_filter = rk_m6.get("external_noise_filter") or (
        "Separate personal self-discipline from external noise or others' indiscipline."
    )

    # 2. Dhan (Wealth, Income Flow & Reserve Protection)
    exp_profile = vy_sum.get("expenditure_profile") or vy_m1.get("expenditure_profile") or "Balanced Outflow"
    sav_verdict = vy_m6.get("sav_balance_verdict") or "SAV balance pending"
    a12_sec = vy_m3.get("second_from_a12") or {}
    reserves_ok = bool(a12_sec.get("reserves_protected_by_benefics", False))
    dhan_points = [
        f"Outflow & Wealth Pattern: {exp_profile} (12H Balance Score: {vy_sum.get('vyaya_balance_score', 'N/A')}/100).",
        f"Ashtakavarga Cashflow Check: {sav_verdict}.",
        (
            f"Reserve Protection (2nd from Vyaya Pada {a12_sec.get('sign', 'A12+1')}): Benefic support is ACTIVE — core savings remain resilient even during high-activity phases."
            if reserves_ok
            else f"Reserve Protection (2nd from Vyaya Pada {a12_sec.get('sign', 'A12+1')}): Keep disciplined buffers/budgets during major expense or transition phases."
        ),
    ]
    if vy_m5.get("bhanga_mitigations"):
        dhan_points.append(f"Protective Factors: {'; '.join(vy_m5['bhanga_mitigations'][:2])}.")

    # 3. Karma (Career Path, Authority & Breakthroughs)
    karma_points = [
        f"Nodal & Raja Yoga Catalyst: {rk_sum.get('macro_verdict', 'Grounded execution drives career elevation')} (Score: {rk_sum.get('nodal_alignment_score', 'N/A')}/100).",
        f"Axis Direction ({axis_name}): {rk_m2.get('axis_balance_solution') or 'Focus on autonomous mastery and clear boundaries.'}",
    ]
    if rk_m5.get("guru_chandala_nuanced_verdict") and rk_m5.get("guru_chandala_nuanced_verdict") != "Absent":
        karma_points.append(f"Guru-Ketu / Wisdom Nuance: {rk_m5['guru_chandala_nuanced_verdict']}.")
    if isinstance(yogas_data.get("triggered_count"), int):
        karma_points.append(f"Classical Yogas Active: {yogas_data['triggered_count']} yogas evaluated in chart synthesis.")

    # 4. Marriage & Partnerships
    mar_promise = mar_sum.get("marriage_promise") or "Relationship & partnership indicators evaluated via D1/D9 synthesis."
    mar_score = mar_sum.get("marital_stability_score")
    mar_timing = mar_sum.get("timing_tendency") or "Dasha-dependent"
    kuja_verdict = mar_sum.get("kuja_dosha_verdict") or "Evaluated"
    mar_types = mar_sum.get("marriage_type_indicators") or []
    marriage_points = [
        f"Partnership Verdict: {mar_promise}" + (f" (Stability Score: {mar_score}/100)." if mar_score is not None else "."),
        f"Timing & Kuja Check: Timing tendency is {mar_timing}; Kuja Dosha status is {kuja_verdict}.",
    ]
    if mar_types:
        marriage_points.append(f"Key Relationship Themes: {', '.join(str(x) for x in mar_types)}.")
    marriage_points.append(
        "Practical Approach: Clear communication, mutual autonomy, and emotional steadiness during Dasha shifts strengthen long-term harmony."
    )

    # 5. Videsh — Kab Aur Kaise (Foreign Travel / Relocation)
    videsha_active = bool(vy_sum.get("videsha_foreign_active", False))
    chara_videsha = ((vy_m4.get("chara_dasha_triggers") or {}).get("videsha_bhramana_signs_shloka_59_60") or [])
    chara_pilgrimage = ((rk_m4.get("chara_dasha_nodal_windows") or {}).get("punyatirthatanam_rashi_ch52_64") or "")
    double_transit_info = vy_m6.get("double_transit_details") or ""
    gochara_info = ((rk_m4.get("gochara_18mo_axis_shift") or {}).get("summary")) or ""
    vt_triggers = vy_m4.get("primary_vimshottari_triggers") or []

    kab_str = (
        f"Foreign/distant movement activates primarily through Vimshottari triggers ({', '.join(vt_triggers[:5]) or '12L / 9L / Rahu-Ketu periods'}), "
        f"Chara Videsha Rashis ({', '.join(chara_videsha[:4]) or 'active Chara windows'}), "
        f"and transit alignment ({gochara_info or double_transit_info or '18-month nodal & Jupiter-Saturn cycles'})."
    )
    kaise_str = (
        "Foreign/distant movement tends to materialize through specialized work/advisory assignments, higher/research pursuits, or structured relocation rather than impulsive leaps."
        if videsha_active
        else "Foreign/distant movement leans toward targeted travel, pilgrimage/retreat, or remote/external collaborations rather than abrupt permanent uprooting."
    )
    if vy_m1.get("retrogression_dasha_note") and "No retrogression" not in str(vy_m1.get("retrogression_dasha_note")):
        kaise_str += f" Timing Note: {vy_m1['retrogression_dasha_note']}"
    if chara_pilgrimage:
        kaise_str += f" Sacred/pilgrimage window aligns with {chara_pilgrimage} (Ch. 52.64)."

    videsh_points = [
        f"Kab (When): {kab_str}",
        f"Kaise (How): {kaise_str}",
    ]

    # 6. MD / AD Timeline
    md_ad_rows = _extract_md_ad_rows(packet)

    # 7. Question / Problem Modulation
    raw_questions: List[str] = [q.strip() for q in (questions or []) if str(q or "").strip()]
    if not raw_questions and problem_context.strip():
        parts = [p.strip() for p in re.split(r"[?\n]+", problem_context.strip()) if p.strip()]
        raw_questions = parts[:4]
    if not raw_questions:
        raw_questions = [
            "How will Dhan (wealth & savings) stabilize and grow?",
            "What is the clearest Karma (career/work) path ahead?",
            "How do Marriage/relationships and Videsh (foreign movement) unfold?",
        ]

    modulated_qa: List[Dict[str, str]] = []
    for q in raw_questions:
        ql = q.lower()
        if any(k in ql for k in ("dhan", "money", "wealth", "finance", "income", "saving", "loss", "paisa")):
            domain = "Dhan & Wealth"
            answer = dhan_points[0] + " " + dhan_points[2]
        elif any(k in ql for k in ("karma", "career", "job", "business", "work", "profession", "kaam")):
            domain = "Karma & Career"
            answer = karma_points[0] + " " + karma_points[1]
        elif any(k in ql for k in ("marri", "shadi", "wife", "husband", "partner", "relationship", "vivah")):
            domain = "Marriage & Bonds"
            answer = marriage_points[0] + " " + marriage_points[1]
        elif any(k in ql for k in ("videsh", "foreign", "abroad", "travel", "relocat", "visa", "bidesh")):
            domain = "Videsh (Kab & Kaise)"
            answer = f"{kab_str} {kaise_str}"
        else:
            domain = "Overall Life & Nodal Root"
            answer = f"{base_human_note} {karma_points[0]}"

        # Same root solution principle, modulated to the client's personal problem/question
        context_tag = f" [Context: {problem_context.strip()}]" if problem_context.strip() else ""
        modulated_solution = (
            f"For your specific question{context_tag}, apply the same core grounding principle in a targeted way: "
            f"keep daily routine and emotional boundaries steady first, avoid reactive high-risk decisions during friction windows, "
            f"and align major steps with your active MD/AD & transit support."
        )
        modulated_qa.append(
            {
                "question": q,
                "domain": domain,
                "answer": answer,
                "modulated_solution": modulated_solution,
            }
        )

    anchors = rk_m6.get("internal_discipline_anchors") or [
        "Keep fixed sleep and meal timings to steady Vata/mind and prevent impulsive decisions.",
        "Practice daily breathwork/mantra grounding and focused execution over external noise.",
    ]
    shanti_list: List[str] = []
    r_shanti = ((rk_m5.get("bphs_shanti_remedies") or {}).get("rahu_remedies") or [])
    k_shanti = ((rk_m5.get("bphs_shanti_remedies") or {}).get("ketu_remedies") or [])
    v_shanti = (vy_m5.get("bphs_shanti_remedies") or [])
    for item in (r_shanti[:2] + k_shanti[:1] + v_shanti[:2]):
        if item and item not in shanti_list:
            shanti_list.append(item)

    return {
        "core_blueprint": {
            "summary": base_human_note,
            "rahu_pole": rk_m2.get("rahu_pole_expression") or f"Rahu ({rahu_pos}) drives expansion & focus.",
            "ketu_pole": rk_m2.get("ketu_pole_expression") or f"Ketu ({ketu_pos}) drives detachment & precision.",
            "external_noise_filter": external_filter,
        },
        "dhan": dhan_points,
        "karma": karma_points,
        "marriage": marriage_points,
        "videsh": videsh_points,
        "md_ad_timeline": md_ad_rows,
        "modulated_qa": modulated_qa,
        "grounding_and_remedies": {
            "anchors": anchors,
            "shanti": shanti_list,
        },
    }


def generate_tier2_life_pdf(
    packet: Dict[str, Any],
    out_path: str | Path,
    questions: Optional[List[str]] = None,
    problem_context: str = "",
    brand_title: str = "Ardhnarishwar Astromedical Solutions",
) -> Path:
    """
    Generates a clean Tier 2 ("Overall Life Decoding") PDF file at `out_path`.
    """
    if FPDF is None:
        raise RuntimeError("fpdf2 is required to generate Tier 2 PDF reports.")

    target = Path(out_path)
    target.parent.mkdir(parents=True, exist_ok=True)

    meta = packet.get("meta") or packet.get("input") or {}
    client_name = str(
        packet.get("name")
        or meta.get("name")
        or "Valued Client"
    ).strip()

    payload = build_tier2_narrative_payload(
        packet=packet,
        questions=questions,
        problem_context=problem_context,
    )

    pdf = _Tier2PDF(client_name=client_name, brand_title=brand_title)
    pdf.add_page()

    # Title Banner
    pdf.set_font("Helvetica", "B", 14)
    pdf.set_text_color(70, 42, 8)
    pdf.multi_cell(
        pdf.epw,
        7.5,
        _safe("TIER 2 OVERALL LIFE DECODING REPORT"),
        align="C",
        new_x="LMARGIN",
        new_y="NEXT",
    )
    pdf.set_font("Helvetica", "", 9.2)
    pdf.set_text_color(60, 60, 60)
    birth_line = " | ".join(
        part for part in (
            f"Client: {client_name}",
            f"DOB/Time: {meta.get('datetime', '')}" if meta.get("datetime") else "",
            f"Place: {meta.get('place', '')}" if meta.get("place") else "",
        ) if part
    )
    pdf.multi_cell(pdf.epw, 5, _safe(birth_line), align="C", new_x="LMARGIN", new_y="NEXT")
    pdf.ln(3)
    pdf.set_text_color(20, 20, 20)

    # 1. Core Life Blueprint
    pdf.section_heading("1. Core Life Blueprint & Nodal Polarity")
    cb = payload["core_blueprint"]
    pdf.body_bullet(cb["summary"], "Root Synthesis")
    pdf.body_bullet(cb["rahu_pole"], "Expansion Pole")
    pdf.body_bullet(cb["ketu_pole"], "Detachment / Precision Pole")
    pdf.body_bullet(cb["external_noise_filter"], "Discipline vs. External Noise")

    # 2. Dhan
    pdf.section_heading("2. Dhan (Wealth Flow, Outflow Balance & Reserves)")
    for pt in payload["dhan"]:
        pdf.body_bullet(pt)

    # 3. Karma
    pdf.section_heading("3. Karma (Career Path, Authority & Breakthroughs)")
    for pt in payload["karma"]:
        pdf.body_bullet(pt)

    # 4. Marriage
    pdf.section_heading("4. Marriage & Partnerships")
    for pt in payload["marriage"]:
        pdf.body_bullet(pt)

    # 5. Videsh (Kab & Kaise)
    pdf.section_heading("5. Videsh (Foreign Travel / Relocation - Kab & Kaise)")
    for pt in payload["videsh"]:
        pdf.body_bullet(pt)

    # 6. MD / AD Timeline
    pdf.section_heading("6. Mahadasha & Antardasha (MD/AD) Timeline")
    if payload["md_ad_timeline"]:
        for idx, row in enumerate(payload["md_ad_timeline"], start=1):
            md_ad_lbl = f"{row.get('md', '-') or '-'} MD / {row.get('ad', '-') or '-'} AD"
            extra = " | ".join(x for x in (row.get("period", ""), row.get("note", "")) if x)
            pdf.body_bullet(extra or "Active Dasha window", f"Window {idx} ({md_ad_lbl})")
    else:
        pdf.body_bullet(
            "Attach explicit dasha timeline in packet['dasha'] to list exact upcoming MD/AD date windows; current active nodal/Vyaya timing triggers are summarized in Sections 1-5."
        )

    # 7. Question-Modulated Guidance & Grounding
    pdf.section_heading("7. Personal Question Modulation & Root Grounding")
    for item in payload["modulated_qa"]:
        pdf.body_bullet(f"[{item['domain']}] {item['answer']}", f"Q: {item['question']}")
        pdf.body_bullet(item["modulated_solution"], "Tailored Application")

    gr = payload["grounding_and_remedies"]
    for anc in gr["anchors"]:
        pdf.body_bullet(anc, "Daily Anchor")
    for sh in gr["shanti"]:
        pdf.body_bullet(sh, "BPHS Alignment")

    pdf.output(str(target))
    return target
