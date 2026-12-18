#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
mkdir -p reports
docker run --rm --user "$(id -u):$(id -g)" -e HOME=/tmp \
  -v "$PWD/data:/lab/data:ro" \
  -v "$PWD/drift:/lab/drift:ro" \
  -v "$PWD/reports:/lab/reports" \
  -v "$PWD/requirements-mlops.txt:/lab/requirements-mlops.txt:ro" \
  -w /lab python:3.12-slim bash -ec '
    python -m venv /tmp/venv
    source /tmp/venv/bin/activate
    python -m pip install --disable-pip-version-check --no-cache-dir -q -r requirements-mlops.txt
    python -m pip check
    python -m pip list | grep -E "^(evidently|pandas|numpy) "
    python drift/drift_report.py
    test -s reports/drift_report.html
  '
ls -lh reports/drift_report.html
