"""Package the same encoded picture with two mixes and editable media."""
from pathlib import Path
import subprocess as sp
import sys

src=Path(sys.argv[1] if len(sys.argv)>1 else 'build/Dance-Music.mp4').resolve()
def run(*cmd):
    sp.run(cmd,check=True)
def export(name,pcm=False):
    args=['ffmpeg','-y','-hide_banner','-loglevel','error','-i',src,'-i','build/mix.wav' if pcm else 'build/narrated.wav']
    if not pcm:args+=['-i','build/Dance.srt']
    args+=['-map','0:v:0','-map','1:a:0','-c:v','copy']
    if not pcm:args+=['-map','2:s:0','-c:a','aac','-ar','48000','-b:a','256k','-c:s','mov_text','-disposition:s:0','0','-metadata:s:s:0','language=zho','-metadata:s:s:0','handler_name=简体中文','-metadata:s:a:0','language=zho']
    else:args+=['-c:a','pcm_s16le']
    args+=['-map_metadata','-1','-metadata','title=澄影 · 丝滑变焦 / '+('音乐版' if pcm else '中文讲解版'),'-metadata','artist=Lucida','-metadata','comment=Letting Go + 溯','-movflags','+faststart',src.parent/name]
    run(*args)
export('Dance-Mandarin.mp4')
export('Dance-Music.mov',True)
run(sys.executable,'tools/timeline.py',src)

