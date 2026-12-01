#!/usr/bin/env bash
set -euo pipefail
# System-level tools used by OCR and legacy document conversion.
if command -v apt-get >/dev/null 2>&1; then
  sudo apt-get update
  sudo apt-get install -y tesseract-ocr tesseract-ocr-eng tesseract-ocr-ben antiword libreoffice
else
  echo "apt-get not found. Install Tesseract OCR (eng+ben), antiword and LibreOffice using your OS package manager."
fi
python -m pip install --upgrade pip
python install_dependencies.py
