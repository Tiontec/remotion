#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
python3 render.py --silent --out "picture.mp4"
python3 timeline.py --master "picture.mp4" --out "Lucida-01.mp4"
python3 check.py "Lucida-01.mp4" | tee notes/check.json
