#!/usr/bin/env bash
# Rebuild the processed outcome panels from the raw CDC WONDER exports. Run from the repo root.
set -euo pipefail
python3 code/01_build_panel_1999_2020.py
python3 code/02_build_panel_1979_2020.py
