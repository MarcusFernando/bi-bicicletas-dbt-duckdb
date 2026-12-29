#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
sha256sum -c evidence/SHA256SUMS
dbt build --profiles-dir . --no-use-colors
python scripts/export_powerbi.py
pytest tests -q
python scripts/check_numbers.py --db bikes.duckdb --exports powerbi_input
