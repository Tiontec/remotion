set -eu
node layout.mjs
inkscape c13.svg --export-text-to-path --export-type=pdf --export-filename="Final/Lucida-Press.pdf" 2>press.log
pdfimages -list Final/Lucida-Press.pdf |head -15
pdftocairo -singlefile -scale-to-x 1080 -scale-to-y 1440 -png Final/Lucida-Press.pdf Final/Lucida-Douyin
pdftocairo -singlefile -scale-to-x 5760 -scale-to-y 7680 -jpeg -jpegopt quality=98,progressive=y,optimize=y Final/Lucida-Press.pdf Final/Lucida-UHD
magick identify -format '%f %wx%h %b\n' Final/*.png Final/*.jpg; magick Final/Lucida-Douyin.png -thumbnail 138x184 check.png
ls -lh Final/
