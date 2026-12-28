#!/usr/bin/env bash
set -euo pipefail
ffmpeg -loglevel error -nostdin -y -threads 2 -i "$1" -map 0:v:0 -map 0:a:0 -map_chapters 0 -filter_threads 1 -vf "scale=720:960:flags=lanczos,format=yuv420p" -c:v libx264 -preset veryfast -threads 2 -crf 21 -maxrate 4600k -bufsize 8300k -c:a copy -movflags +faststart "$2"
