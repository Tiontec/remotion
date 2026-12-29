#!/bin/bash
set -eu
node layout.mjs
for i in "$@"; do
 inkscape "c$i.svg" --export-width=459 --export-type=png --export-filename="c$i.png" 2>tmp.log
done
magick montage $(printf 'c%s.png ' "$@") -geometry '+4+5' -tile "$#x1" -background '#eeeeee' samples.jpg
