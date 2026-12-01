#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
./run_extract.sh
./run_app.sh
