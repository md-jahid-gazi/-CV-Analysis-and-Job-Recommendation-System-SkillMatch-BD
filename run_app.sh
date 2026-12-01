#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
source .venv/bin/activate
streamlit run app/app.py --server.address 0.0.0.0 --server.port 8501
