#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
source .venv/bin/activate
mlflow ui --backend-store-uri ./mlruns --host 0.0.0.0 --port 5000
