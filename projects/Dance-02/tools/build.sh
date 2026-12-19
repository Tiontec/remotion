#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
python3 data/compare.py
python3 mix.py
python3 tools/test_timing.py
python3 render.py
python3 tools/finish.py
python3 tools/validate.py build/Dance-Music.mp4 --out build/checks/music
python3 tools/validate.py build/Dance-Mandarin.mp4 --out build/checks/mandarin
