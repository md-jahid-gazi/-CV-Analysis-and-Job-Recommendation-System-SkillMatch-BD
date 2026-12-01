#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
source .venv/bin/activate
python -m src.extraction.run_extraction --input data/job_pdfs --output data/processed/jobs.jsonl
