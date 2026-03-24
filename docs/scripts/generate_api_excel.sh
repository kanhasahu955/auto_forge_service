#!/usr/bin/env bash
# Generate API_REFERENCE.xlsx - run from backend/ or via: bash docs/scripts/generate_api_excel.sh
set -e
cd "$(dirname "$0")/../.."
PYTHON=$(command -v python3 2>/dev/null || command -v python 2>/dev/null || { echo "Error: python not found. Install Python 3."; exit 1; })
$PYTHON -m pip install openpyxl -q 2>/dev/null || true
$PYTHON docs/scripts/generate_api_reference_excel.py
echo "Created: docs/API_REFERENCE.xlsx"
