#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
mkdir -p build
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
python3 score.py
python3 mix.py
python3 render.py -o build/Lucida-Dance.mp4
python3 timeline.py build/Lucida-Dance.mp4
ffmpeg -v error -y -i build/picture.mp4 -i build/music.wav -map 0:v:0 -map 1:a:0 -c:v copy -c:a aac -ar 48000 -b:a 256k -movflags +faststart build/Lucida-Music.mp4
ffmpeg -v error -y -i build/picture.mp4 -i build/mix.wav -map 0:v:0 -map 1:a:0 -c:v copy -c:a pcm_s16le -ar 48000 -movflags +faststart build/Lucida-Dance.mov
python3 check.py build/Lucida-Dance.mp4 build/verification.json
reference=""
for file in build/Lucida-Dance.mp4 build/Lucida-Music.mp4 build/Lucida-Dance.mov; do
    hash=$(ffmpeg -v error -i "$file" -map 0:v:0 -c:v copy -f hash -hash sha256 -)
    if [[ -n "$reference" && "$hash" != "$reference" ]]; then
        printf 'Video track mismatch in %s\n' "$file" >&2
        exit 1
    fi
    reference="$hash"
    ffprobe -v error -show_entries stream=codec_name,duration,start_time,width,height,r_frame_rate,nb_frames,channels "$file"
done
