#!/usr/bin/env python3
"""Render stills, boards, quick previews and downloadable H.264 edits."""
import argparse, os, time, subprocess,sys
from PIL import Image
from pathlib import Path
os.chdir(Path(__file__).parent)
from shots import *
def render_frame(f):
    if f<210:intro(f)
    elif f<490:evidence(f,False)
    elif f<614:multiply(f)
    elif f<987:graph(f)
    elif f<1230:tap_demo(f)
    elif f<1484:evidence(f,True)
    elif f<1655:
        from optics import flight
        flight(f)
    elif f<1982:dial_demo(f)
    elif f<2254:
        from dots import swarm
        bg(ink);swarm(f)
    else:
        from dots import close
        close(f)
    if not args.no_captions:caption(f)
    return G.buf
if __name__=='__main__':
    ap=argparse.ArgumentParser()
    ap.add_argument('--board',type=int,nargs='+')
    ap.add_argument('--width',type=int,default=1080)
    ap.add_argument('--step',type=int,default=1)
    ap.add_argument('--start',type=int,default=0);ap.add_argument('--end',type=int,default=2502)
    ap.add_argument('--no-captions',action='store_true')
    ap.add_argument('-o',default='build/Dance.mp4')
    args=ap.parse_args()
    Path(args.o).parent.mkdir(parents=True,exist_ok=True)
    start(args.width)
    t0=time.time()
    if args.board:
        nc=min(4,len(args.board))
        img=Image.new('RGB',(G.w*nc,G.h*((len(args.board)+nc-1)//nc)))
        for i,f in enumerate(args.board):
            img.paste(Image.fromarray(render_frame(f)),(G.w*(i%nc),G.h*(i//nc)))
        img.save(args.o)
        print(len(args.board),'frames in',round(time.time()-t0,2),'seconds')
    else:
        if not Path('build/mix.wav').exists():subprocess.run([sys.executable,'mix.py'],check=True)
        cmd=['ffmpeg','-y','-v','error','-f','rawvideo','-pixel_format','rgba','-video_size',f'{G.w}x{G.h}','-framerate',f'60/{args.step}','-i','pipe:0','-ss',str(args.start/60),'-t',str((args.end-args.start)/60),'-i','build/mix.wav','-map','0:v:0','-map','1:a:0','-c:v','libx264','-threads','3','-preset','veryfast','-crf','16','-pix_fmt','yuv420p','-vf','scale=out_color_matrix=bt709:out_range=tv','-colorspace','bt709','-color_trc','bt709','-color_primaries','bt709','-c:a','aac','-b:a','256k','-ar','48000','-movflags','+faststart','-metadata','title=Dance | 澄影 · 丝滑变焦','-metadata','artist=Lucida','-metadata','comment=DR MØB & Chris Linton – Fearless Funk (Slowed) / Mandarin narration',args.o]
        p=subprocess.Popen(cmd,stdin=subprocess.PIPE)
        try:
            for f in range(args.start,args.end,args.step):
                p.stdin.write(render_frame(f))
                if (f-args.start)%(60*args.step)==0:print(f,round(time.time()-t0,1),flush=True)
        finally:
            p.stdin.close()
            status=p.wait()
        if status:raise SystemExit(status)
        print('Rendered',args.o,'in',round(time.time()-t0,1),'s')
