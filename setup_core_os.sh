#!/data/data/com.termux/files/usr/bin/bash
set -euo pipefail

ROOT_DIR="${HOME}/ardhnarishwar-astro-core"

echo "=== [1/4] Creating Ardhnarishwar-Astromedical-OS Directory Layout ==="
mkdir -p "${ROOT_DIR}"/{core,plugins,bphs_houses,packets,vendors}
touch "${ROOT_DIR}/core/__init__.py"
touch "${ROOT_DIR}/plugins/__init__.py"
touch "${ROOT_DIR}/bphs_houses/__init__.py"

for plugin in kp_system numerology prashna svg_renderer medical_astro pdf_exporter; do
  if [ ! -f "${ROOT_DIR}/plugins/${plugin}.py" ]; then
    cat <<PYEOF > "${ROOT_DIR}/plugins/${plugin}.py"
"""
plugins/${plugin}.py
Plugin stub for Ardhnarishwar-Astromedical-OS.
Consumes unified chart_packet without initializing duplicate ephemeris backends.
"""

def run(packet: dict) -> dict:
    return {"status": "stub", "plugin": "${plugin}"}
PYEOF
  fi
done

echo "=== [2/4] Installing Termux Native & Pre-Compiled ARM64 Packages ==="
pkg update -y
pkg install -y git python clang make rust binutils python-numpy libxml2 libxslt

echo "=== [3/4] Installing Python Runtime Dependencies ==="
python -m pip install --upgrade pip setuptools wheel
python -m pip install pyswisseph skyfield jplephem tzdata reportlab fpdf2

echo "=== [4/4] Verifying bphs_houses/tenth_house_bphs.py & Core Imports ==="
TENTH_FILE="${ROOT_DIR}/bphs_houses/tenth_house_bphs.py"
if [ -f "${TENTH_FILE}" ]; then
  echo "[OK] Found ${TENTH_FILE}"
else
  echo "[WARN] Missing ${TENTH_FILE} — place your 10th-house BPHS evaluator there."
fi

python -c "import swisseph, skyfield, jplephem, tzdata, reportlab, fpdf; print('[OK] All ARM64 Python dependencies verified.')"
python -c "from core.chart_packet import build_chart_packet, to_tenth_house_input; print('[OK] chart_packet ready.')"
