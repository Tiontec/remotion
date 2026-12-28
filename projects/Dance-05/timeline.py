"""Conform 60 fps picture, chapter markers and stereo soundtrack."""
from pathlib import Path
import os,sys,subprocess as sp
root=Path(__file__).resolve().parent
os.chdir(root)
sec=lambda beat:1.33+beat*10/23
chapters=[(0,'澄影相机 · 光的去向'),(sec(8),'街角与桌边'),(sec(16),'液态玻璃面板'),(sec(24),'非线性变焦'),(sec(40),'360° 全景'),(sec(64),'双摄 · 双片门全开'),(sec(76),'实况照片'),(sec(88),'天光'),(sec(96),'澄影相册'),(sec(112),'再看一眼'),(sec(120),'iOS 与 Android'),(sec(128),'作者与开源项目')]
meta=';FFMETADATA1\ntitle=澄影相机 · 光的去向\n'
for (a,title),b in zip(chapters,[i[0] for i in chapters[1:]]+[60.4]):
    meta+=f'[CHAPTER]\nTIMEBASE=1/1000\nSTART={round(a*1000)}\nEND={round(b*1000)}\ntitle={title}\n'
Path('notes/chapters.txt').write_text(meta)
Path('notes/beats.csv').write_text('quarter_note,seconds,nearest_frame\n'+''.join(f'{i},{sec(i):.6f},{round(sec(i)*60)}\n' for i in range(-3,136)))
if __name__=='__main__':
    out,*files=sys.argv[1:]
    for p in files:
        if not Path(p).is_file():raise FileNotFoundError(p)
    entries='\n'.join("file '"+str(Path(f).resolve())+"'" for f in files)+'\n'
    order=Path('picture-order.txt')
    order.write_text(entries)
    try:
        sp.run(['ffmpeg','-v','error','-nostdin','-y','-f','concat','-safe','0','-i',str(order),'-i','assets/track.flac','-i','notes/chapters.txt','-map','0:v:0','-map','1:a:0','-map_metadata','2','-map_chapters','2','-t','60.400','-c:v','copy','-c:a','aac','-b:a','256k','-movflags','+faststart',out],check=True)
    finally:order.unlink()
