from __future__ import annotations
import unicodedata
from plugins.i18n_hi import CLINICAL_LABELS_HI, COVER_HI, SECTION_HEADERS_HI, tr_dosha, tr_planet, tr_sign
"""
plugins/pdf_exporter.py
Multi-page A4 Client Consultation PDF Report Generator (fpdf2)
for Ardhnarishwar-Astromedical-OS (ardhnarishwar.in).
"""

from pathlib import Path
from typing import Any, Dict

from fpdf import FPDF

try:
    import fpdf.image_parsing as _fpdf_img_parse
    _orig_is_iccp_valid = _fpdf_img_parse.is_iccp_valid
    def _safe_is_iccp_valid(iccp, filename):
        try:
            return _orig_is_iccp_valid(iccp, filename)
        except Exception:
            return False
    _fpdf_img_parse.is_iccp_valid = _safe_is_iccp_valid
except Exception:
    pass




HI_LABELS = {
    "client_profile": "1. जातक एवं जन्म विवरण (CLIENT & NATAL PROFILE)",
    "d1_planets": "2. लग्न कुंडली ग्रह स्थिति एवं केपी स्वामी (D1 & KP LORDS)",
    "sav": "3. सर्वाष्टकवर्ग (राशि 1-12)",
    "medical": "4. ज्योतिष-चिकित्सा एवं आयुर्वेदिक निदान (ASTROMEDICAL & AYURVEDIC)",
    "ishta_kashta": "5. इष्ट एवं कष्ट फल (0-60)",
    "kp_cusps": "6. केपी 12 भाव स्पष्ट (KP 12 CUSPS)",
    "dasha": "7. सक्रिय विंशोत्तरी एवं शूला दशा",
    "gochara_remedy": "8. गोचर, उपाय एवं प्रश्न",
    "bphs": "9. बृहत पाराशर होरा शास्त्र (BPHS) भाव विश्लेषण",
    "muhurta": "8. मुहूर्त एवं दैनिक पंचांग",
    "compat": "9. अष्टकूट गुण मिलान एवं कुज दोष",
    "jaimini": "10. जैमिनी अर्गला/आरूढ़ पद, उपग्रह एवं नारायणा दशा",
    "varshaphal": "11. ताजिक वर्षफल (वार्षिक प्रवेश)",
    "name": "नाम",
    "dob": "जन्म समय",
    "lagna": "लग्न",
    "caution": "सावधानी",
    "remedies": "उपाय",
}

def _resolve_deva_font() -> str | None:
    root = Path(__file__).resolve().parent.parent
    candidates = [
        root / "assets" / "fonts" / "NotoSansDevanagari-Regular.ttf",
        Path("/data/data/com.termux/files/usr/share/fonts/truetype/noto/NotoSansDevanagari-Regular.ttf"),
        Path("/system/fonts/NotoSansDevanagari-Regular.ttf"),
    ]
    for c in candidates:
        if c.exists() and c.stat().st_size > 10000:
            return str(c)
    return None

_USE_UNICODE_FONT = False

def _safe(text: Any) -> str:
    if text is None:
        return ""
    if isinstance(text, bytes):
        s = text.decode("utf-8", errors="ignore")
    else:
        s = str(text).encode("utf-8", errors="ignore").decode("utf-8")
    if globals().get("_USE_UNICODE_FONT"):
        return s
    return (unicodedata.normalize("NFC", s) if globals().get("_USE_UNICODE_FONT") else s.encode("latin-1", "replace").decode("latin-1"))



    if lang == "hi" and has_deva:
        if _has_devanagari(raw):
            return raw
        return _safe_latin(raw)
    return _safe_latin(raw)


def _has_devanagari(text: Any) -> bool:
    s = str(text or "")
    return any("ऀ" <= ch <= "ॿ" for ch in s)

def _safe_latin(text: Any) -> str:
    s = str(text if text is not None else "")
    return unicodedata.normalize("NFC", s) if globals().get("_USE_UNICODE_FONT") else s.encode("latin-1", "replace").decode("latin-1")



def _resolve_logo_path() -> str | None:
    root = Path(__file__).resolve().parent.parent
    candidates = [
        root / "assets" / "logo_full.png",
        root / "assets" / "logo.png",
        root / "assets" / "logo.jpg",
        root / "assets" / "ama_logo.png",
        root / "assets" / "ardhnarishwar_logo.png",
        root / "web" / "logo.png",
        root / "web" / "assets" / "logo.png",
    ]
    for c in candidates:
        if c.exists() and c.stat().st_size > 1000:
            return str(c)
    return None


class AstroPDF(FPDF):
    def set_font(self, family: str | None = None, style: str = "", size: float = 0) -> None:
        if family is not None and globals().get("_USE_UNICODE_FONT") and getattr(self, "_has_deva", False):
            if family.lower() in {"helvetica", "arial", "times", "courier", "dejavu", "staticlatin", ""}:
                family = "NotoDevanagari"
        elif family is not None and family.lower() in {"helvetica", "arial", "times", "courier", "staticlatin"}:
            family = "DejaVu"
        super().set_font(family=family, style=style, size=size)

    def _register_unicode_fonts(self) -> None:
        dejavu_reg = Path("/data/data/com.termux/files/usr/share/fonts/TTF/DejaVuSans.ttf")
        dejavu_bold = Path("/data/data/com.termux/files/usr/share/fonts/TTF/DejaVuSans-Bold.ttf")
        noto_deva = Path("assets/fonts/NotoSansDevanagari-Regular.ttf")
        if not noto_deva.exists():
            noto_deva = Path("/system/fonts/NotoSerifDevanagari-Regular.ttf")

        self._has_deva = False
        has_dejavu = False

        if dejavu_reg.exists():
            self.add_font("DejaVu", style="", fname=str(dejavu_reg))
            self.add_font("DejaVu", style="B", fname=str(dejavu_bold if dejavu_bold.exists() else dejavu_reg))
            self.add_font("DejaVu", style="I", fname=str(dejavu_reg))
            self.add_font("DejaVu", style="BI", fname=str(dejavu_bold if dejavu_bold.exists() else dejavu_reg))
            has_dejavu = True

        if noto_deva.exists():
            for st in ("", "B", "I", "BI"):
                self.add_font("NotoDevanagari", style=st, fname=str(noto_deva))
            self._has_deva = True

        if hasattr(self, "set_text_shaping"):
            try:
                self.set_text_shaping(use_shaping_engine=True)
            except Exception:
                pass

        if globals().get("_USE_UNICODE_FONT") and self._has_deva and has_dejavu and hasattr(self, "set_fallback_fonts"):
            try:
                self.set_fallback_fonts(["DejaVu"], exact_match=False)
            except TypeError:
                self.set_fallback_fonts(["DejaVu"])
        elif self._has_deva and hasattr(self, "set_fallback_fonts"):
            try:
                self.set_fallback_fonts(["NotoDevanagari"], exact_match=False)
            except TypeError:
                self.set_fallback_fonts(["NotoDevanagari"])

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




def _render_grand_logo_intro_page(pdf: AstroPDF, packet: Dict[str, Any], lang: str = "en") -> None:
    """Render Page 1 as a full-page grand brand introduction cover with large gold logo."""
    meta = packet.get("birth_meta") or {}
    is_hi = lang == "hi"
    font_fam = "StaticLatin" if (is_hi and getattr(pdf, "_has_deva", False)) else "Helvetica"
    pdf.add_page()

    # Pure White Studio Canvas
    pdf.set_fill_color(255, 255, 255)
    pdf.rect(0, 0, 210, 297, style="F")

    # Double Antique Metallic Gold Border Frame
    pdf.set_draw_color(180, 134, 42)
    pdf.set_line_width(1.0)
    pdf.rect(9, 9, 192, 279)
    pdf.set_draw_color(218, 185, 107)
    pdf.set_line_width(0.35)
    pdf.rect(12.5, 12.5, 185, 272)

    # Top Heritage Tagline
    pdf.set_y(22)
    pdf.set_font(font_fam, "B", 9.5)
    pdf.set_text_color(161, 98, 7)
    top_tag = COVER_HI["top_tagline"] if is_hi else "JYOTISH  |  AYURVEDA  |  ENDOCRINE & NADI DIAGNOSTIC SCIENCE"
    pdf.cell(0, 6, _safe(top_tag), align="C", new_x="LMARGIN", new_y="NEXT")

    # Large Centerpiece Gold Embossed Logo (126mm wide, centered at x=42)
    logo_path = _resolve_logo_path()
    if logo_path:
        pdf.image(logo_path, x=42, y=38, w=126)
        pdf.set_y(172)
    else:
        pdf.set_y(95)
        pdf.set_font(font_fam, "B", 22)
        pdf.set_text_color(120, 53, 15)
        pdf.cell(0, 10, "ARDHNARISHWAR", align="C", new_x="LMARGIN", new_y="NEXT")
        pdf.set_font(font_fam, "B", 13)
        pdf.set_text_color(161, 98, 7)
        pdf.cell(0, 8, "ASTROMEDICAL SOLUTIONS  |  CONSULTING", align="C", new_x="LMARGIN", new_y="NEXT")
        pdf.set_y(140)

    # Gold Divider Line
    pdf.set_draw_color(180, 134, 42)
    pdf.set_line_width(0.5)
    pdf.line(45, pdf.get_y(), 165, pdf.get_y())
    pdf.ln(6)

    # Grand Dossier Title
    pdf.set_font(font_fam, "B", 13.5 if is_hi else 14)
    pdf.set_text_color(120, 53, 15)
    rep_title = COVER_HI["report_title"] if is_hi else "CLINICAL ASTROMEDICAL & AYURVEDIC DIAGNOSTIC REPORT"
    pdf.cell(0, 7, _safe(rep_title), align="C", new_x="LMARGIN", new_y="NEXT")

    pdf.set_font(font_fam, "", 10)
    pdf.set_text_color(51, 65, 85)
    prep_lbl = COVER_HI["prepared_for"] if is_hi else "Prepared Exclusively For:"
    pdf.cell(0, 6, _safe(f"{prep_lbl}  {meta.get('name', 'Valued Client')}"), align="C", new_x="LMARGIN", new_y="NEXT")

    pdf.ln(10)

    # Bottom Royal Authority Plate
    pdf.set_fill_color(254, 249, 235)
    pdf.set_draw_color(218, 185, 107)
    pdf.rect(20, 224, 170, 46, style="DF")

    pdf.set_xy(20, 228)
    pdf.set_font(font_fam, "B", 10.5)
    pdf.set_text_color(120, 53, 15)
    c_title = COVER_HI["consultant_title"] if is_hi else "S. RAJA  |  Medical Astrologer & Clinical Advisor"
    pdf.cell(170, 6, _safe(c_title), align="C", new_x="LMARGIN", new_y="NEXT")

    pdf.set_x(20)
    pdf.set_font(font_fam, "", 8.8)
    pdf.set_text_color(30, 41, 59)
    c_sub = COVER_HI["consultant_sub"] if is_hi else "Founder, Ardhnarishwar Astromedical Solutions  |  Expert Consultant, Ask.Ayurveda"
    pdf.cell(170, 5.5, _safe(c_sub), align="C", new_x="LMARGIN", new_y="NEXT")

    pdf.set_x(20)
    pdf.set_font(font_fam, "B", 9.0)
    pdf.set_text_color(146, 64, 14)
    c_line = COVER_HI["contact_line"] if is_hi else "www.ardhnarishwar.in   |   WhatsApp & Private Desk: +91-9111855115"
    pdf.cell(170, 6, _safe(c_line), align="C", new_x="LMARGIN", new_y="NEXT")

    pdf.set_x(20)
    pdf.set_font(font_fam, "I", 8.0)
    pdf.set_text_color(100, 116, 139)
    e_line = COVER_HI["engine_line"] if is_hi else "Proprietary Multi-System Engine: Parashari  *  KP Sub-Lord  *  Bhrigu Nandi Nadi  *  Tridosha-Endocrine"
    pdf.cell(170, 5, _safe(e_line), align="C", new_x="LMARGIN", new_y="NEXT")


def _render_branded_cover_page(pdf: AstroPDF, packet: Dict[str, Any], lang: str = "en") -> None:
    """Render Page 2 as a luxury, ad-style Ardhnarishwar Astromedical Solutions dossier cover."""
    meta = packet.get("birth_meta") or {}
    d1 = packet.get("D1") or {}
    med = (packet.get("plugins") or {}).get("medical") or {}
    prak = med.get("prakriti_dosha") or {}
    dasha = packet.get("dasha") or {}
    vim = dasha.get("vimshottari") if isinstance(dasha, dict) else {}
    if not isinstance(vim, dict):
        vim = dasha if isinstance(dasha, dict) else {}
    is_hi = lang == "hi"
    font_fam = "StaticLatin" if (is_hi and getattr(pdf, "_has_deva", False)) else "Helvetica"

    pdf.add_page()

    # Outer & inner luxury antique-gold frame
    pdf.set_draw_color(180, 134, 42)
    pdf.set_line_width(0.8)
    pdf.rect(8, 8, 194, 281)
    pdf.set_draw_color(218, 185, 107)
    pdf.set_line_width(0.3)
    pdf.rect(11, 11, 188, 275)

    # Top Pure White Studio Header for Gold Embossed Logo
    pdf.set_fill_color(255, 255, 255)
    pdf.rect(12, 12, 186, 60, style="F")

    logo_path = _resolve_logo_path()
    if logo_path:
        try:
            pdf.image(logo_path, x=79, y=13, w=52)
            pdf.set_y(66)
        except Exception:
            pdf.set_y(22)
    else:
        pdf.set_y(22)

    pdf.set_font(font_fam, "B", 8.8)
    pdf.set_text_color(161, 98, 7)
    ad_sub = COVER_HI["ad_sub"] if is_hi else "PRECISION MEDICAL ASTROLOGY  |  ENDOCRINE & TRIDOSHA DIAGNOSTICS  |  KAPHA-PITTA-VATA ALIGNMENT"
    pdf.cell(0, 5, _safe(ad_sub), align="C", new_x="LMARGIN", new_y="NEXT")

    pdf.ln(4)

    # Ad-style Hero Positioning Banner
    pdf.set_fill_color(120, 53, 15)
    pdf.set_text_color(255, 251, 235)
    pdf.set_font(font_fam, "B", 10.5 if is_hi else 11.2)
    ad_ban = COVER_HI["ad_banner"] if is_hi else "WHEN STANDARD BLOOD REPORTS MISS THE ROOT CAUSE, YOUR CHART REVEALS IT."
    pdf.cell(0, 9, _safe(ad_ban), fill=True, align="C", new_x="LMARGIN", new_y="NEXT")

    pdf.ln(3)
    pdf.set_text_color(30, 41, 59)
    pdf.set_font(font_fam, "", 8.8)
    ad_intro = COVER_HI["ad_intro"] if is_hi else (
        "Ardhnarishwar Astromedical Solutions (AMA) bridges classical Parashari, KP Sub-Lord, "
        "Bhrigu Nandi Nadi, and Ayurvedic Tridosha-Endocrine science into a single clinical-grade diagnostic dossier."
    )
    pdf.multi_cell(pdf.epw, 5.0, _safe(ad_intro), align="C", new_x="LMARGIN", new_y="NEXT")

    pdf.ln(3)

    # Consultation Pillars Box
    pdf.set_fill_color(254, 249, 235)
    pdf.set_draw_color(218, 185, 107)
    y_box = pdf.get_y()
    pdf.rect(14, y_box, 182, 76, style="DF")

    pdf.set_xy(17, y_box + 3)
    pdf.set_font(font_fam, "B", 9.5)
    pdf.set_text_color(120, 53, 15)
    p_head = COVER_HI["pillars_heading"] if is_hi else "OUR SIGNATURE CLINICAL & ASTROMEDICAL CONSULTATION PILLARS"
    pdf.cell(0, 6, _safe(p_head), new_x="LMARGIN", new_y="NEXT")

    if is_hi:
        pillars = [
            (COVER_HI["p1_t"], COVER_HI["p1_d"]),
            (COVER_HI["p2_t"], COVER_HI["p2_d"]),
            (COVER_HI["p3_t"], COVER_HI["p3_d"]),
            (COVER_HI["p4_t"], COVER_HI["p4_d"]),
        ]
    else:
        pillars = [
            ("1. Endocrine & Hormonal Root-Cause Audit", "Thyroid, Adrenal, LH/FSH, Pituitary & Metabolic Axis mapping via D1-D9 & Vargottama matrix."),
            ("2. Ayurvedic Prakriti & Ritu Protocol", "Personalized Vata-Pitta-Kapha stabilization, seasonal regimen & non-invasive tissue-salt guidance."),
            ("3. Kundli, Chakra & Nadi Alignment", "Targeted planetary & subtle-body balancing for chronic stress, sleep & emotional polarity."),
            ("4. Career, Wealth & City Suitability", "Astro-locality & Dasha timing analysis for high-stakes business, relocation & life decisions."),
        ]
    for title, desc in pillars:
        pdf.set_x(17)
        pdf.set_font(font_fam, "B", 8.8)
        pdf.set_text_color(146, 64, 14)
        pdf.cell(0, 5, _safe(f"* {title}"), new_x="LMARGIN", new_y="NEXT")
        pdf.set_x(21)
        pdf.set_font(font_fam, "", 8.1)
        pdf.set_text_color(51, 65, 85)
        pdf.multi_cell(172, 4.4, _safe(desc), new_x="LMARGIN", new_y="NEXT")
        pdf.ln(0.6)

    pdf.set_y(y_box + 80)

    # Confidential Client Dossier Card
    pdf.set_fill_color(248, 250, 252)
    pdf.set_draw_color(148, 163, 184)
    y_cli = pdf.get_y()
    pdf.rect(14, y_cli, 182, 46, style="DF")

    pdf.set_xy(17, y_cli + 3)
    pdf.set_font(font_fam, "B", 9.5)
    pdf.set_text_color(15, 23, 42)
    d_head = COVER_HI["dossier_heading"] if is_hi else "CONFIDENTIAL CLIENT DIAGNOSTIC DOSSIER"
    pdf.cell(0, 6, _safe(d_head), new_x="LMARGIN", new_y="NEXT")

    lagna_sign = tr_sign((d1.get("Lagna") or {}).get("sign", "N/A"), lang)
    dom_prakriti = tr_dosha(prak.get("dominant", "N/A"), lang)
    cur_md = tr_planet(vim.get("current_mahadasha") or vim.get("mahadasha") or "Active", lang)
    cur_ad = tr_planet(vim.get("current_antardasha") or vim.get("antardasha") or "", lang)

    if is_hi:
        client_rows = [
            f"जातक का नाम:  {meta.get('name', 'Client')}",
            f"जन्म तिथि एवं संशोधित समय:  {meta.get('datetime', 'N/A')} ({meta.get('timezone', 'Asia/Kolkata')})",
            f"जन्म स्थान निर्देशांक:  अक्षांश {meta.get('latitude', '')}, देशांतर {meta.get('longitude', '')}",
            f"लग्न:  {lagna_sign}   |   मुख्य प्रकृति:  {dom_prakriti}   |   दशा:  {cur_md} {cur_ad}".strip(),
        ]
    else:
        client_rows = [
            f"Prepared Exclusively For:  {meta.get('name', 'Valued Client')}",
            f"Birth Date & Rectified Time:  {meta.get('datetime', 'N/A')} ({meta.get('timezone', 'Asia/Kolkata')})",
            f"Birth Coordinates:  Lat {meta.get('latitude', '')}, Lon {meta.get('longitude', '')}",
            f"Ascendant (Lagna):  {lagna_sign}   |   Core Prakriti:  {dom_prakriti}   |   Dasha:  {cur_md} {cur_ad}".strip(),
        ]
    pdf.set_font(font_fam, "", 8.6)
    pdf.set_text_color(30, 41, 59)
    for row in client_rows:
        pdf.set_x(19)
        pdf.cell(0, 5.2, _safe(row), new_x="LMARGIN", new_y="NEXT")

    # Bottom Consultant & Booking Call-to-Action Card
    pdf.set_y(228)
    pdf.set_fill_color(254, 243, 199)
    pdf.set_draw_color(180, 134, 42)
    pdf.rect(14, 228, 182, 50, style="DF")

    pdf.set_xy(17, 231)
    pdf.set_font(font_fam, "B", 10.0)
    pdf.set_text_color(120, 53, 15)
    desk_h = COVER_HI["desk_heading"] if is_hi else "CONSULTANT & PRIVATE BOOKING DESK"
    pdf.cell(0, 6, _safe(desk_h), align="C", new_x="LMARGIN", new_y="NEXT")

    pdf.set_font(font_fam, "B", 9.2)
    pdf.set_text_color(15, 23, 42)
    c_t = COVER_HI["consultant_title"] if is_hi else "S. RAJA  |  Medical Astrologer & Holistic Clinical Advisor"
    pdf.cell(0, 5.5, _safe(c_t), align="C", new_x="LMARGIN", new_y="NEXT")

    pdf.set_font(font_fam, "", 8.4)
    pdf.set_text_color(51, 65, 85)
    c_s = COVER_HI["consultant_sub"] if is_hi else "Registered Expert Consultant on Ask.Ayurveda  |  Founder, Ardhnarishwar Astromedical Solutions"
    pdf.cell(0, 5, _safe(c_s), align="C", new_x="LMARGIN", new_y="NEXT")

    pdf.ln(1)
    pdf.set_font(font_fam, "B", 8.8)
    pdf.set_text_color(120, 53, 15)
    c_c = COVER_HI["contact_line"] if is_hi else "Website: www.ardhnarishwar.in   |   Private Consultation & WhatsApp: +91-9111855115"
    pdf.cell(0, 5.5, _safe(c_c), align="C", new_x="LMARGIN", new_y="NEXT")

    pdf.ln(1)
    pdf.set_font(font_fam, "I", 7.6)
    pdf.set_text_color(71, 85, 105)
    d_n = COVER_HI["desk_note"] if is_hi else "100% Strictly Confidential Clinical-Astromedical Audit. Remedies & Protocols Customized Post 1-on-1 Review."
    pdf.cell(0, 4.5, _safe(d_n), align="C", new_x="LMARGIN", new_y="NEXT")


def generate_pdf_report(packet: Dict[str, Any], output_path: str | Path, lang: str = "en") -> Path:
    # ==================== PAGE 4 ADD-ONS: MUHURTA & COMPATIBILITY ====================
    out_path = Path(output_path).expanduser().resolve()
    out_path.parent.mkdir(parents=True, exist_ok=True)
    pdf = AstroPDF(orientation="P", unit="mm", format="A4")
    globals()["_USE_UNICODE_FONT"] = (str(lang).lower() == "hi")
    lang = (lang or packet.get("lang") or "en").lower()
    globals()["_USE_UNICODE_FONT"] = (lang == "hi")
    pdf._register_unicode_fonts()
    pdf.set_auto_page_break(auto=True, margin=15)
    _render_grand_logo_intro_page(pdf, packet, lang=lang)
    _render_branded_cover_page(pdf, packet, lang=lang)
    pdf.add_page()

    muhurta_data = (packet.get("plugins") or {}).get("muhurta") or {}
    compat_data = (packet.get("plugins") or {}).get("compatibility") or {}

    if muhurta_data.get("status") == "ok" or compat_data.get("status") == "ok":
        if pdf.get_y() > 220:
            pdf.add_page()
        else:
            pdf.ln(4)

    if muhurta_data.get("status") == "ok":
        pdf.section_title(SECTION_HEADERS_HI["muhurta"] if lang == "hi" else "8. Muhurta & Daily Panchanga Screening")
        pdf.set_font("Helvetica", "", 9)
        windows = muhurta_data.get("windows") or {}
        rk = windows.get("rahu_kalam") or ""
        ab = windows.get("abhijit_muhurta") or ""
        rk_str = f"{rk.get('start', '')} - {rk.get('end', '')}" if isinstance(rk, dict) else str(rk)
        ab_str = f"{ab.get('start', '')} - {ab.get('end', '')}" if isinstance(ab, dict) else str(ab)
        tb = muhurta_data.get("tara_bala") or {}
        cb = muhurta_data.get("chandra_bala") or {}

        pdf.cell(
            0, 5.5,
            _safe(
                f"Target Window: {muhurta_data.get('query_datetime') or muhurta_data.get('muhurta_datetime', 'N/A')}  |  "
                f"Overall Rating: {muhurta_data.get('verdict') or muhurta_data.get('overall_rating', 'N/A')}"
            ),
            new_x="LMARGIN", new_y="NEXT",
        )
        pdf.cell(
            0, 5.5,
            _safe(f"Rahu Kalam: {rk_str}  |  Abhijit Muhurta: {ab_str}"),
            new_x="LMARGIN", new_y="NEXT",
        )
        pdf.cell(
            0, 5.5,
            _safe(
                f"Tara Bala: {tb.get('tara_name') or tb.get('name') or tb.get('tara', 'N/A')} ({tb.get('favorable', '')})  |  "
                f"Chandra Bala: House {cb.get('house_from_natal_moon') or cb.get('house', 'N/A')} ({cb.get('favorable', '')})"
            ),
            new_x="LMARGIN", new_y="NEXT",
        )
        pdf.ln(3)

    if compat_data.get("status") == "ok":
        pdf.section_title(f"9. Ashtakoota Guna Milan (36-Point) & Kuja Dosha :: vs {compat_data.get('partner_name', 'Partner')}")
        pdf.set_font("Helvetica", "B", 9.5)
        pdf.cell(
            0, 6,
            _safe(f"Total Score: {compat_data.get('total_score', 0)} / 36.0   |   Verdict: {compat_data.get('verdict', '')}"),
            new_x="LMARGIN", new_y="NEXT",
        )
        kootas = compat_data.get("kootas") or {}
        nadi = kootas.get("nadi") or {}
        bhakoot = kootas.get("bhakoot") or {}
        kuja = compat_data.get("kuja_dosha") or {}
        k_p1 = kuja.get("primary") or {}
        k_p2 = kuja.get("partner") or {}

        pdf.set_font("Helvetica", "", 8.5)
        pdf.cell(
            0, 5.2,
            _safe(
                f"Nadi: {nadi.get('score', 0)}/8 ({nadi.get('primary_nadi', '')} vs {nadi.get('partner_nadi', '')}, "
                f"Dosha={nadi.get('dosha')}, Cancelled={nadi.get('cancelled')})  |  "
                f"Bhakoot: {bhakoot.get('score', 0)}/7 (Dosha={bhakoot.get('dosha')}, Cancelled={bhakoot.get('cancelled')})"
            ),
            new_x="LMARGIN", new_y="NEXT",
        )
        pdf.cell(
            0, 5.2,
            _safe(
                f"Kuja (Manglik) Dosha: Primary={k_p1.get('severity', 'N/A')} | "
                f"Partner={k_p2.get('severity', 'N/A')} | Balanced={kuja.get('balanced', False)}"
            ),
            new_x="LMARGIN", new_y="NEXT",
        )
        pdf.ln(2)

    # ==================== PAGE 5: JAIMINI EXTENDED & TAJAKA VARSHAPHAL ====================
    jaimini_data = (packet.get("plugins") or {}).get("jaimini_extended") or {}
    varsha_data = (packet.get("plugins") or {}).get("varshaphal") or {}

    if jaimini_data.get("status") == "ok" or varsha_data.get("status") == "ok":
        pdf.add_page()

    if jaimini_data.get("status") == "ok":
        pdf.section_title("10. Jaimini Arudha Padas, Solar Upagrahas & Narayana Dasha")
        arudhas = jaimini_data.get("arudha_padas") or {}
        al = arudhas.get("arudha_lagna") or {}
        a6 = arudhas.get("roga_pada_a6") or {}
        a8 = arudhas.get("mrityu_pada_a8") or {}
        a12 = arudhas.get("upapada_a12") or {}

        pdf.set_font("Helvetica", "", 9)
        pdf.cell(
            0, 5.5,
            _safe(
                f"AL (A1): {al.get('sign', 'N/A')} ({al.get('placed_in_d1_house', '')}H)  |  "
                f"Roga Pada (A6): {a6.get('sign', 'N/A')} ({a6.get('placed_in_d1_house', '')}H)"
            ),
            new_x="LMARGIN", new_y="NEXT",
        )
        pdf.cell(
            0, 5.5,
            _safe(
                f"Mrityu Pada (A8): {a8.get('sign', 'N/A')} ({a8.get('placed_in_d1_house', '')}H)  |  "
                f"Upapada (A12): {a12.get('sign', 'N/A')} ({a12.get('placed_in_d1_house', '')}H)"
            ),
            new_x="LMARGIN", new_y="NEXT",
        )

        nd = jaimini_data.get("narayana_dasha") or {}
        nd_act = nd.get("active") or {}
        if nd_act:
            pdf.cell(
                0, 5.5,
                _safe(
                    f"Active Narayana Dasha: {nd_act.get('sign', 'N/A')} "
                    f"({nd_act.get('start', '')} to {nd_act.get('end', '')})"
                ),
                new_x="LMARGIN", new_y="NEXT",
            )

        upas = jaimini_data.get("solar_upagrahas") or {}
        if upas:
            upa_tokens = [
                f"{u_name}: {u_val.get('sign', '')} ({u_val.get('d1_house', '')}H)"
                for u_name, u_val in upas.items()
            ]
            pdf.set_font("Helvetica", "", 8.5)
            pdf.cell(
                0, 5.2,
                _safe("Solar Upagrahas: " + " | ".join(upa_tokens)),
                new_x="LMARGIN", new_y="NEXT",
            )
        pdf.ln(3)

    if varsha_data.get("status") == "ok":
        yr = varsha_data.get("target_year", "")
        pdf.section_title(f"11. Tajaka Varshaphal (Annual Solar Return :: {yr})")
        v_lagna = varsha_data.get("varsha_lagna") or {}
        muntha = varsha_data.get("muntha") or {}
        sahams = varsha_data.get("sahams") or {}
        punya = sahams.get("punya_saham") or {}
        roga = sahams.get("roga_saham") or {}

        pdf.set_font("Helvetica", "", 9)
        pdf.cell(
            0, 5.5,
            _safe(
                f"Solar Return: {varsha_data.get('solar_return_datetime', 'N/A')}  |  "
                f"Varsha Lagna: {v_lagna.get('sign', 'N/A')}"
            ),
            new_x="LMARGIN", new_y="NEXT",
        )
        pdf.cell(
            0, 5.5,
            _safe(
                f"Varshesha (Year Lord): {varsha_data.get('varshesha_year_lord', 'N/A')}  |  "
                f"Muntha: {muntha.get('sign', 'N/A')} ({muntha.get('placed_in_varsha_house', '')}H)"
            ),
            new_x="LMARGIN", new_y="NEXT",
        )
        pdf.cell(
            0, 5.5,
            _safe(
                f"Punya Saham: {punya.get('sign', 'N/A')} {punya.get('degree_in_sign', 0)} deg  |  "
                f"Roga Saham: {roga.get('sign', 'N/A')} {roga.get('degree_in_sign', 0)} deg"
            ),
            new_x="LMARGIN", new_y="NEXT",
        )
        pdf.ln(2)

        mudda = varsha_data.get("mudda_dasha") or []
        if mudda:
            m_headers = [("Lord", 38), ("Days", 28), ("Start Date", 62), ("End Date", 62)]
            pdf.set_font("Helvetica", "B", 8.5)
            pdf.set_fill_color(226, 232, 240)
            for label, w in m_headers:
                pdf.cell(w, 6, _safe(label), border=1, fill=True, align="C")
            pdf.ln()

            pdf.set_font("Helvetica", "", 8.5)
            for row in mudda:
                pdf.cell(38, 5.2, _safe(str(row.get("lord", ""))), border=1)
                pdf.cell(28, 5.2, _safe(str(row.get("days", ""))), border=1, align="R")
                pdf.cell(62, 5.2, _safe(str(row.get("start", ""))), border=1, align="C")
                pdf.cell(62, 5.2, _safe(str(row.get("end", ""))), border=1, align="C")
                pdf.ln()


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


    # ================= PAGE 1: NATAL & PLANETARY POSITIONS =================
    pdf.add_page()
    pdf.section_title(SECTION_HEADERS_HI["client_profile"] if lang == "hi" else "1. CLIENT & NATAL PROFILE")
    pdf.set_font("Helvetica", "", 9)
    lagna = d1.get("Lagna") or {}
    for line in [
        f"Name: {meta.get('name', 'Client')}   |   DOB/TOB: {meta.get('datetime', '')} ({meta.get('timezone', '')})",
        f"Coordinates: Lat {meta.get('latitude', '')}, Lon {meta.get('longitude', '')}",
        f"Lagna: {lagna.get('sign', '')} {lagna.get('degree_in_sign', 0.0):.2f} deg   |   Atmakaraka (AK): {ck.get('AK', 'N/A')}   |   Karakamsa (D9): {kk.get('sign', 'N/A')}",
        f"Numerology: Mulank={num.get('psychic_number')} ({num.get('psychic_planet')}), Bhagyank={num.get('destiny_number')} ({num.get('destiny_planet')}), Chaldean Name={num.get('chaldean_name', {}).get('compound')}/{num.get('chaldean_name', {}).get('root')}",
    ]:
        pdf.cell(0, 5.5, _safe(line), new_x="LMARGIN", new_y="NEXT")

    pdf.section_title(SECTION_HEADERS_HI["d1_planets"] if lang == "hi" else "2. D1 PLANETARY POSITIONS & KP LORDS")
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

    pdf.section_title(SECTION_HEADERS_HI["sav_grid"] if lang == "hi" else "3. SARVASHTAKAVARGA (SAV BY RASHI 1-12)")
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
    pdf.section_title(SECTION_HEADERS_HI["medical_diag"] if lang == "hi" else "4. ASTROMEDICAL & AYURVEDIC DIAGNOSTICS")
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
    varg = med.get("vargottama") or {}
    ay_yogas = med.get("aspects_and_yogas") or {}
    glands = med.get("endocrine_glands") or []
    dasha_clin = med.get("dasha_clinical") or {}
    extra_lines = [
        f"Seasonal Ritu Alert: {prakriti.get('seasonal_alert', 'N/A')}",
        f"Vargottama Bodies ({varg.get('count', 0)}): {', '.join(varg.get('planets') or ['None'])}",
    ]
    if varg.get("diagnostic_masking_note"):
        extra_lines.append(f"Diagnostic Masking Note: {varg['diagnostic_masking_note']}")
    if dasha_clin.get("current_mahadasha"):
        extra_lines.append(f"Active Clinical Dasha: {dasha_clin.get('current_mahadasha', '')} MD / {dasha_clin.get('current_antardasha', '')} AD (Lagnesh: {dasha_clin.get('lagna_lord', '')})")
    for eline in extra_lines:
        pdf.multi_cell(pdf.epw, 5.2, _safe(eline), new_x="LMARGIN", new_y="NEXT")
    c_yogas = ay_yogas.get("clinical_yogas") or []
    if c_yogas:
        pdf.ln(1)
        pdf.set_font("Helvetica", "B", 8.5)
        pdf.cell(0, 5.2, _safe(CLINICAL_LABELS_HI["clinical_yogas"] if lang == "hi" else "Clinical Yogas & Parashari Drishti Findings:"), new_x="LMARGIN", new_y="NEXT")
        pdf.set_font("Helvetica", "", 8.2)
        for cy in c_yogas[:4]:
            pdf.multi_cell(pdf.epw, 4.8, _safe(f"  - {cy.get('name', '')} [{cy.get('mechanism', '')}]: {cy.get('clinical_impact', '')}"), new_x="LMARGIN", new_y="NEXT")
    if glands:
        pdf.ln(1)
        pdf.set_font("Helvetica", "B", 8.5)
        pdf.cell(0, 5.2, _safe(CLINICAL_LABELS_HI["endocrine_audit"] if lang == "hi" else "Endocrine Gland & Organ-House Audit:"), new_x="LMARGIN", new_y="NEXT")
        pdf.set_font("Helvetica", "", 8.2)
        for gl in glands[:4]:
            drivers = ", ".join(gl.get("drivers") or [])
            pdf.multi_cell(pdf.epw, 4.8, _safe(f"  - {gl.get('gland', '')} ({gl.get('house', '')}H | {gl.get('severity', '')} | Drivers: {drivers}): {gl.get('mechanism', '')}"), new_x="LMARGIN", new_y="NEXT")

    pdf.section_title(SECTION_HEADERS_HI["ishta_kashta"] if lang == "hi" else "5. ISHTA & KASHTA PHALA (0-60 SCALE)")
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

    pdf.section_title(SECTION_HEADERS_HI["kp_cusps"] if lang == "hi" else "6. KP 12 PLACIDUS HOUSE CUSPS")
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
    pdf.section_title(SECTION_HEADERS_HI["dasha_varsha"] if lang == "hi" else "7. ACTIVE VIMSHOTTARI & SHOOLA DASHA TIMELINE")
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
    pdf.section_title(SECTION_HEADERS_HI["gochara_remedy"] if lang == "hi" else "8. LIVE GOCHARA, REMEDIATION & PRASHNA")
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

    pdf.section_title(SECTION_HEADERS_HI["bphs_houses"] if lang == "hi" else "9. BPHS HOUSE EVALUATIONS")
    pdf.set_font("Helvetica", "", 8.2)
    for h_key in ("H1", "H2", "H4", "H5", "H6", "H7", "H8", "H10", "H12"):
        h_data = bphs_h.get(h_key) or {}
        if not h_data or not h_data.get("sign"):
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

    yogas_data = (packet.get("plugins") or {}).get("yogas") or {}
    if yogas_data.get("status") == "ok":
        if pdf.get_y() > 210:
            pdf.add_page()
        else:
            pdf.ln(4)
        y_title = (
            "12. नवमांश-प्रमाणित शास्त्रीय राजयोग (D1 + D9 FRUCTIFYING YOGAS)"
            if lang == "hi"
            else "12. NAVAMSA-VERIFIED CLASSICAL & RAAJA YOGAS (D1 + D9 FILTER)"
        )
        pdf.section_title(y_title)
        pdf.set_font("Helvetica", "B", 8.4)
        d1_cnt = yogas_data.get("d1_active_count", yogas_data.get("active_count", 0))
        d9_cnt = yogas_data.get("active_count", 0)
        rp = yogas_data.get("confirmed_raaja_pairs") or yogas_data.get("raaja_pairs") or []
        rp_str = ", ".join(["-".join(pair) for pair in rp]) if rp else "None"
        summary_line = (
            f"Rules Audited: {yogas_data.get('rules_checked', 170)} | "
            f"D1 Active: {d1_cnt} -> D9 Fructifying: {d9_cnt} | "
            f"Raaja Yoga Pairs: {rp_str}"
        )
        pdf.multi_cell(pdf.epw, 5.2, _safe(summary_line), new_x="LMARGIN", new_y="NEXT")
        active_list = yogas_data.get("active_yogas") or []
        if active_list:
            for y_item in active_list[:16]:
                parts = ", ".join(y_item.get("participants") or [])
                parts_tag = f" | Planets: {parts}" if parts else ""
                d9_tag = f" | {y_item.get('d9_status', 'D9 Verified')}"
                ref = f" (Ref p.{y_item['pdf_page']})" if y_item.get("pdf_page") else ""
                pdf.set_font("Helvetica", "B", 8.1)
                header_line = f"* {y_item.get('name', '')} [{y_item.get('category', '')}]{d9_tag}{parts_tag}{ref}"
                pdf.multi_cell(pdf.epw, 4.6, _safe(header_line), new_x="LMARGIN", new_y="NEXT")
                meaning = y_item.get("meaning") or ""
                if meaning:
                    pdf.set_font("Helvetica", "", 7.9)
                    pdf.multi_cell(pdf.epw, 4.3, _safe(f"   Effect: {meaning}"), new_x="LMARGIN", new_y="NEXT")
        else:
            pdf.set_font("Helvetica", "", 8.2)
            pdf.multi_cell(
                pdf.epw,
                5.0,
                _safe("No D1 yogas achieved direct Navamsa (D9) repetition or Kendra/Trikona D9 confirmation."),
                new_x="LMARGIN",
                new_y="NEXT",
            )

    mp_data = (packet.get("plugins") or {}).get("marriage_predictor") or {}
    if mp_data.get("status") == "ok":
        if pdf.get_y() > 205:
            pdf.add_page()
        else:
            pdf.ln(4)
        m_title = (
            "13. बृहत् पाराशर होरा शास्त्र विवाह एवं कलत्र विश्लेषण (BPHS VOL 1-2 MARRIAGE)"
            if lang == "hi"
            else "13. BPHS VOL 1-2 MACRO MARRIAGE & KALATRA ANALYSIS (25 RULES)"
        )
        pdf.section_title(m_title)
        msum = mp_data.get("summary") or {}
        m1 = mp_data.get("module_1_d1_kalatra") or {}
        m2 = mp_data.get("module_2_d9_navamsa") or {}
        m3 = mp_data.get("module_3_upapada") or {}
        m4 = mp_data.get("module_4_timing") or {}
        m5 = mp_data.get("module_5_yogas_kuja") or {}
        m6 = mp_data.get("module_6_av_gochara") or {}

        pdf.set_font("Helvetica", "B", 8.4)
        pdf.multi_cell(
            pdf.epw,
            5.0,
            _safe(
                f"Verdict: {msum.get('marriage_promise', '')} | "
                f"Stability Score: {msum.get('marital_stability_score', 0)}/100 | "
                f"Timing: {msum.get('timing_tendency', '')} | "
                f"Kuja Dosha: {msum.get('kuja_dosha_verdict', '')}"
            ),
            new_x="LMARGIN",
            new_y="NEXT",
        )
        pdf.set_font("Helvetica", "", 8.0)
        lines = [
            f"D1 7th House ({m1.get('seventh_house_sign', '')}): Lord {m1.get('seventh_lord', '')} in {m1.get('seventh_lord_house', '')}H ({m1.get('seventh_lord_dignity', '')}) | Venus in {(m1.get('kalatrakaraka_venus') or {}).get('house', '')}H ({(m1.get('kalatrakaraka_venus') or {}).get('dignity', '')})",
            f"7L Phala (Ch.24): {m1.get('seventh_lord_phala', '')}",
            f"D9 Navamsa: Lagna={m2.get('d9_lagna_sign', '')}, 7H={m2.get('d9_seventh_sign', '')} (Lord {m2.get('d9_seventh_lord', '')}) | Vargottama: {', '.join(m2.get('vargottama_factors') or ['None'])}",
            f"Upapada (UL): {m3.get('upapada_lagna_sign', '')} (Lord {m3.get('upapada_lord', '')}) | Darapada (A7): {m3.get('darapada_a7_sign', '')} | 2nd from UL Separation Risk: {(m3.get('second_from_ul') or {}).get('separation_risk_active', False)}",
            f"Timing Triggers: Vimshottari={', '.join(m4.get('primary_vimshottari_triggers') or [])} | Chara={', '.join((m4.get('chara_dasha_vivaha_signs') or [])[:5])} | Kalachakra={', '.join(m4.get('kalachakra_vivaha_signs') or [])}",
            f"Ashtakavarga & Saham: 7H SAV={m6.get('sav_7th_house', 0)} ({m6.get('sav_7th_verdict', '')}) | Vivaha Saham={(m6.get('vivaha_saham') or {}).get('sign', '')}",
        ]
        kd = m5.get("kuja_dosha") or {}
        if kd.get("bhanga_reasons"):
            lines.append(f"Kuja Bhanga (Ch.83): {'; '.join(kd['bhanga_reasons'])}")
        for ln in lines:
            pdf.multi_cell(pdf.epw, 4.5, _safe(f"* {ln}"), new_x="LMARGIN", new_y="NEXT")

        trig = mp_data.get("triggered_rules") or []
        if trig:
            pdf.set_font("Helvetica", "B", 8.1)
            pdf.multi_cell(
                pdf.epw,
                4.8,
                _safe(f"Active BPHS Marriage Rules ({len(trig)}/{msum.get('rules_audited', 25)} Triggered):"),
                new_x="LMARGIN",
                new_y="NEXT",
            )
            pdf.set_font("Helvetica", "", 7.8)
            for r in trig[:12]:
                pdf.multi_cell(
                    pdf.epw,
                    4.3,
                    _safe(f"  - [{r['rule_id']}] {r['outcome']} ({r['bphs_ref']}) | {r['evidence']}"),
                    new_x="LMARGIN",
                    new_y="NEXT",
                )

    vy_data = (packet.get("plugins") or {}).get("twelfth_house") or {}
    if vy_data.get("status") == "ok":
        if pdf.get_y() > 205:
            pdf.add_page()
        else:
            pdf.ln(4)
        v_title = (
            "14. बृहत् पाराशर होरा शास्त्र व्यय, विदेश एवं मोक्ष विश्लेषण (BPHS VOL 1-2 12TH HOUSE)"
            if lang == "hi"
            else "14. BPHS VOL 1-2 MACRO 12TH HOUSE (VYAYA / FOREIGN / MOKSHA — 25 RULES)"
        )
        pdf.section_title(v_title)
        vsum = vy_data.get("summary") or {}
        m1 = vy_data.get("module_1_d1_vyaya") or {}
        m2 = vy_data.get("module_2_vargas_d9_d12") or {}
        m3 = vy_data.get("module_3_padas_al_a12") or {}
        m4 = vy_data.get("module_4_timing") or {}
        m5 = vy_data.get("module_5_yogas_bhanga") or {}
        m6 = vy_data.get("module_6_av_gochara") or {}

        pdf.set_font("Helvetica", "B", 8.4)
        pdf.multi_cell(
            pdf.epw,
            5.0,
            _safe(
                f"Verdict: {vsum.get('macro_verdict', '')} | "
                f"Balance Score: {vsum.get('vyaya_balance_score', 0)}/100 | "
                f"Outflow: {vsum.get('expenditure_profile', '')} | "
                f"VRY: {vsum.get('vipareeta_raja_yoga', '')}"
            ),
            new_x="LMARGIN",
            new_y="NEXT",
        )
        pdf.set_font("Helvetica", "", 8.0)
        d1_12l_d9 = m2.get("d1_12l_in_d9") or {}
        d12_info = m2.get("d12_dwadasamsa_karmic_debt") or {}
        chara = m4.get("chara_dasha_triggers") or {}
        lines = [
            f"D1 12th House ({m1.get('twelfth_house_sign', '')}): Lord {m1.get('twelfth_lord', '')} in {m1.get('twelfth_lord_house', '')}H ({m1.get('twelfth_lord_dignity', '')}) | Occupants: {', '.join(m1.get('twelfth_house_occupants') or ['None'])}",
            f"12L Phala (Ch.24): {m1.get('twelfth_lord_phala', '')}",
            f"D9 & D12 Synthesis: 12L in D9={d1_12l_d9.get('sign', '')} ({d1_12l_d9.get('dasha_grade', '')}) | Vargottama: {', '.join(m2.get('vargottama_12th_factors') or ['None'])} | D12 12L={d12_info.get('d12_twelfth_lord', '')}",
            f"Padas (Ch.29-30): AL={m3.get('arudha_lagna_al_sign', '')} | A12/UL={m3.get('vyaya_pada_a12_ul_sign', '')} ({m3.get('a12_house_from_al', '')}H from AL) | 2nd from A12 Protected: {(m3.get('second_from_a12') or {}).get('reserves_protected_by_benefics', False)}",
            f"Timing Triggers: Vimshottari={', '.join((m4.get('primary_vimshottari_triggers') or [])[:6])} | Chara Videsha={', '.join((chara.get('videsha_bhramana_signs_shloka_59_60') or [])[:5])}",
            f"Ashtakavarga Balance: {m6.get('sav_balance_verdict', '')} | Venus 12H BAV={m6.get('venus_bav_in_12th') if m6.get('venus_bav_in_12th') is not None else 'N/A'}",
        ]
        if m5.get("bhanga_mitigations"):
            lines.append(f"Bhanga / Protection: {'; '.join(m5['bhanga_mitigations'])}")
        if m5.get("bphs_shanti_remedies"):
            lines.append(f"BPHS Shanti Remedies: {'; '.join(m5['bphs_shanti_remedies'])}")
        for ln in lines:
            pdf.multi_cell(pdf.epw, 4.5, _safe(f"* {ln}"), new_x="LMARGIN", new_y="NEXT")

        trig = vy_data.get("triggered_rules") or []
        if trig:
            pdf.set_font("Helvetica", "B", 8.1)
            pdf.multi_cell(
                pdf.epw,
                4.8,
                _safe(f"Active BPHS 12th House Rules ({len(trig)}/{vsum.get('rules_audited', 25)} Triggered):"),
                new_x="LMARGIN",
                new_y="NEXT",
            )
            pdf.set_font("Helvetica", "", 7.8)
            for r in trig[:12]:
                pdf.multi_cell(
                    pdf.epw,
                    4.3,
                    _safe(f"  - [{r['rule_id']}] {r['outcome']} ({r['bphs_ref']}) | {r['evidence']}"),
                    new_x="LMARGIN",
                    new_y="NEXT",
                )

    rk_data = (packet.get("plugins") or {}).get("rahu_ketu_root") or {}
    if rk_data.get("status") == "ok":
        if pdf.get_y() > 200:
            pdf.add_page()
        else:
            pdf.ln(4)
        rk_title = (
            "15. राहु-केतु मूल चुंबकीय ऊर्जा एवं समाधान (BPHS VOL 1-2 RAHU-KETU ROOT)"
            if lang == "hi"
            else "15. BPHS VOL 1-2 RAHU-KETU MAGNETIC ROOT & HUMAN SOLUTION (25 RULES)"
        )
        pdf.section_title(rk_title)
        rsum = rk_data.get("summary") or {}
        m1 = rk_data.get("module_1_core_polarity") or {}
        m2 = rk_data.get("module_2_axis_organ_reactions") or {}
        m3 = rk_data.get("module_3_vargas_d9_d12") or {}
        m4 = rk_data.get("module_4_timing_gochara") or {}
        m5 = rk_data.get("module_5_yogas_shanti") or {}
        m6 = rk_data.get("module_6_astromedical_human") or {}

        pdf.set_font("Helvetica", "B", 8.4)
        pdf.multi_cell(
            pdf.epw,
            5.0,
            _safe(
                f"Verdict: {rsum.get('macro_verdict', '')} | "
                f"Alignment Score: {rsum.get('nodal_alignment_score', 0)}/100 | "
                f"Rahu: {rsum.get('rahu_position', '')} | Ketu: {rsum.get('ketu_position', '')}"
            ),
            new_x="LMARGIN",
            new_y="NEXT",
        )
        pdf.set_font("Helvetica", "", 8.0)
        lines = [
            f"Human Root Synthesis: {m6.get('human_narrative', '')}",
            f"Axis Polarity: {m2.get('rahu_pole_expression', '')} || {m2.get('ketu_pole_expression', '')}",
            f"D9 & D12 Audit: D9 Rahu={m3.get('d9_rahu_sign', '')} ({m3.get('d9_rahu_dignity', '')}) | Vargottama={m3.get('vargottama_nodal_axis', False)} | {m3.get('d12_lineage_note', '')}",
            f"Guru-Chandala Nuance: {m5.get('guru_chandala_nuanced_verdict', '')} | Chara Pilgrimage Rashi (Ch.52.64): {(m4.get('chara_dasha_nodal_windows') or {}).get('punyatirthatanam_rashi_ch52_64', '')}",
            f"External Noise Filter: {m6.get('external_noise_filter', '')}",
        ]
        org_map = m2.get("magnetic_organ_reaction_map") or []
        if org_map:
            org_str = "; ".join(
                f"{o['planet']} ({o['organ_system']} -> {o['magnetic_pole']})" for o in org_map[:4]
            )
            lines.append(f"Magnetic Organ Reactions: {org_str}")
        if m5.get("structural_mitigations"):
            lines.append(f"BPHS Mitigations: {'; '.join(m5['structural_mitigations'][:3])}")
        shanti = m5.get("bphs_shanti_remedies") or {}
        if shanti.get("rahu_remedies"):
            lines.append(f"BPHS Shanti Anchors: {shanti['rahu_remedies'][0]} | {shanti['ketu_remedies'][0]}")
        for ln in lines:
            pdf.multi_cell(pdf.epw, 4.5, _safe(f"* {ln}"), new_x="LMARGIN", new_y="NEXT")

        trig = rk_data.get("triggered_rules") or []
        if trig:
            pdf.set_font("Helvetica", "B", 8.1)
            pdf.multi_cell(
                pdf.epw,
                4.8,
                _safe(f"Active BPHS Rahu-Ketu Rules ({len(trig)}/{rsum.get('rules_audited', 25)} Triggered):"),
                new_x="LMARGIN",
                new_y="NEXT",
            )
            pdf.set_font("Helvetica", "", 7.8)
            for r in trig[:12]:
                pdf.multi_cell(
                    pdf.epw,
                    4.3,
                    _safe(f"  - [{r['rule_id']}] {r['outcome']} ({r['bphs_ref']}) | {r['evidence']}"),
                    new_x="LMARGIN",
                    new_y="NEXT",
                )

    pdf.output(str(out_path))
    return out_path


def run(packet: Dict[str, Any], output_path: str | Path, lang: str = "en") -> Dict[str, Any]:
    plugins = packet.get("plugins") or {}
    saved = generate_pdf_report(packet, output_path, lang=lang)
    return {"status": "ok", "pdf_path": str(saved)}
