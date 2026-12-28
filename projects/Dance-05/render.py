from film import *
import argparse,sys,time

def stamp(sec):
    t=round(1000*sec)
    return f"{t//3600000:02d}:{t//60000%60:02d}:{t//1000%60:02d},{t%1000:03d}"
def srt():
    Path('Lucida.srt').write_text(''.join(f'{i+1}\n{stamp(T0+a*BEAT)} --> {stamp(T0+b*BEAT)}\n{s}\n\n' for i,(a,b,s) in enumerate(cues)),encoding='utf-8-sig')
if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--start',type=int,default=0);p.add_argument('--end',type=int,default=N)
    p.add_argument('--out',default='Lucida.mp4');p.add_argument('--silent',action='store_true')
    p.add_argument('--clean',action='store_true');p.add_argument('--poster',type=float)
    a=p.parse_args()
    srt()
    if a.poster is not None:
        draw((a.poster-T0)/BEAT,False).save(a.out);sys.exit()
    args=['ffmpeg','-nostdin','-v','error','-y','-f','rawvideo','-pix_fmt','rgba','-s',f'{W}x{H}','-r',str(FPS),'-i','pipe:0']
    if not a.silent:args+=['-ss',str(a.start/FPS),'-i','assets/track.flac','-t',str((a.end-a.start)/FPS),'-c:a','aac','-b:a','256k']
    args+=['-map_metadata','-1','-vf','scale=out_color_matrix=bt709:out_range=tv,format=yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-c:v','libx264','-crf','16','-preset','veryfast','-threads','2','-movflags','+faststart',a.out]
    t0=time.monotonic();p=subprocess.Popen(args,stdin=subprocess.PIPE)
    try:
        for n in range(a.start,a.end):
            d=draw((n/FPS-T0)/BEAT,not a.clean)
            p.stdin.write(d.buf.data)
            if (n-a.start)%120==0:print(n,round(time.monotonic()-t0,1),flush=True)
    finally:
        p.stdin.close()
        if p.wait():raise RuntimeError('FFmpeg export failed')
