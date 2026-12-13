# Ardhnarishwar-Astromedical-OS (`v1.2.0`)

Modular Vedic, KP, and Astromedical consultation engine optimized for **Termux (ARM64)** and **Ardhnarishwar Astromedical Solutions** (`https://www.ardhnarishwar.in/`).

## Features (`v1.2.0`)
- **Core Ephemeris & Dashas:** Unified chart packet (`core/chart_packet.py`), D1 & divisional charts, Ashtakavarga (`SAV`/`BAV`), Chara Karakas, Karakamsa, and Vimshottari + Shoola Dashas (`core/dasha_engine.py`).
- **12-House BPHS Evaluators:** Shared context engine (`bphs_houses/base_house.py`) with evaluators for all 12 houses (`first_house_bphs.py` through `twelfth_house_bphs.py`).
- **KP System (`plugins/kp_system.py`):** Star Lords, 249 Sub Lords, Sub-Sub Lords, 12 Placidus cusps, and 4-level ABCD house significators.
- **Medical & Remedial Plugins:** Prakriti/dosha & Ayu/Ishta-Kashta diagnostics (`plugins/medical_astro.py`), live Gochara transits (`plugins/transit_gochara.py`), and Dasha/Gochara/Maraka/Dusthana-aware remediation + gemstone cautions (`plugins/remedy_engine.py`).
- **Numerology, Prashna, SVG & 4-Page PDF:** Chaldean numerology (`plugins/numerology.py`), horary/Tajika Prashna (`plugins/prashna.py`), SVG/ASCII rendering (`plugins/svg_renderer.py`), and 4-page A4 PDF consultations (`plugins/pdf_exporter.py`).
- **Muhurta Screener (`plugins/muhurta.py`):** Rahu Kalam, Yamaganda, Gulika Kalam, Abhijit Muhurta, Choghadiya, plus natal Tara Bala and Chandra Bala.

## Quick Usage (Termux)
```bash
python generate_packet.py \
  --name "Client Name" \
  --dt "1990-03-15T10:30:00" \
  --tz "Asia/Kolkata" \
  --lat 28.6139 \
  --lon 77.2090 \
  --prashna-house 6 \
  --prashna-text "Health & recovery" \
  --pdf

python -m unittest discover -s tests -v


## License & Attribution

Licensed under the **GNU Affero General Public License v3.0 (AGPL-3.0)**. See [`LICENSE`](LICENSE) and [`NOTICE`](NOTICE) for full terms and upstream credits (`@chethandvg`, `@atolat`, `@pandaypr`, and Swiss Ephemeris).

## Extended Diagnostics (`v1.4.0`)
- **Jaimini Extended (`core/jaimini_extended.py`)**: 12 House Arudha Padas (`A1–A12` with 1st/7th exception rules, highlighting `A6` Roga Pada & `A8` Mrityu Pada), Solar Upagrahas (`Dhuma`, `Vyatipata`, `Parivesha`, `Indrachapa`, `Upaketu`), and Jaimini Narayana Dasha.
- **Tajaka Varshaphal (`plugins/varshaphal.py`)**: Exact annual solar return via Swiss Ephemeris, Muntha progression, Varshesha (Year Lord), Punya & Roga Sahams, and Mudda Dasha (`--varshaphal-year`).
