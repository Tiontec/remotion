#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
mkdir -p build notes
python3 render.py --start 0 --end 500 --silent --out build/open.mp4
python3 render.py --start 500 --end 1696 --silent --out build/01.mp4
python3 render.py --start 1696 --end 2976 --silent --out build/02.mp4
python3 render.py --start 2976 --end 3624 --silent --out build/03.mp4
python3 timeline.py build/Lucida-02.mp4 build/open.mp4 build/01.mp4 build/02.mp4 build/03.mp4
python3 check.py build/Lucida-02.mp4 | tee notes/check.json
bash mobile.sh build/Lucida-02.mp4 build/Lucida-02-Mobile.mp4
python3 check.py build/Lucida-02-Mobile.mp4 | tee notes/check-mobile.json
python3 render.py --poster 2.9 --out build/Lucida-02-Cover.jpg
python3 board.py build/Lucida-02.mp4 build/Lucida-02-Storyboard.jpg
cp Lucida.srt build/Lucida.srt
