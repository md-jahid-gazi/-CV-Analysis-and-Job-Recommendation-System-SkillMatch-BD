#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
PYTHON_BIN="${PYTHON_BIN:-python3}"
$PYTHON_BIN -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip wheel
pip install -r requirements.txt
mkdir -p data/job_pdfs data/processed models artifacts screenshots mlruns
echo "Setup complete. Activate with: source .venv/bin/activate"
echo "Optional OCR: sudo apt install tesseract-ocr tesseract-ocr-eng tesseract-ocr-ben"
