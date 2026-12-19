#!/usr/bin/env bash
# Run from a checkout or from the extracted source package.
set -euo pipefail
cd "$(dirname "$0")/.."
export LIBGL_ALWAYS_SOFTWARE="${LIBGL_ALWAYS_SOFTWARE:-1}"
python3 data/compare.py
python3 mix.py
python3 render.py -o build/Dance.mp4
ffmpeg -nostdin -y -v error -i build/Dance.mp4 -i build/mix.wav \
    -map 0:v:0 -map 1:a:0 -map_metadata -1 -c:v copy -c:a pcm_s16le \
    -metadata title="Dance | 澄影 · 丝滑变焦" -metadata artist=Lucida -movflags +faststart build/Dance.mov
python3 tools/timeline.py build/Dance.mp4
python3 tools/validate.py build/Dance.mp4
