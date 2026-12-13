# Ardhnarishwar-Astromedical-OS (ardhnarishwar-astro-core)

Unified, high-performance Vedic Astrology & Astromedical Diagnostics Engine optimized for Android Termux (ARM64).

## Features (v1.0)
- Core Ephemeris (core/chart_packet.py): D1, 20 Vargas (D1-D60), SAV/BAV (Rashi 1-12), 8 Chara Karakas, Karakamsa/Swamsha, Shadbala, Yogas, Panchanga.
- Deterministic Dashas (core/dasha_engine.py): Vimshottari (MD/AD + active period) and Jaimini Shoola Dasha.
- Plugins (plugins/): kp_system, medical_astro, numerology, prashna, svg_renderer, pdf_exporter (3-page A4 fpdf2 PDF).
- BPHS House Evaluators (bphs_houses/): 10th House (tenth_house_bphs.py) & 12th House (twelfth_house_bphs.py).

## Termux (ARM64) Setup
    git clone https://github.com/ardhnarishwar-ai/ardhnarishwar-astro-core.git
    cd ardhnarishwar-astro-core
    bash setup_core_os.sh

## 1-Command CLI Usage
    python generate_packet.py --name "Client Name" --dt "1990-03-15T10:30:00" --tz "Asia/Kolkata" --lat 28.6139 --lon 77.2090 --pdf

## Run Smoke Tests
    python -m unittest discover -s tests -v

## License
GNU Affero General Public License v3.0 (AGPL-3.0). See LICENSE and NOTICE.
