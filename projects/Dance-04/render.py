from film import *
import argparse,sys,time
N=4230
def stamp(sec):
    t=round(1000*sec)
    return f"{t//3600000:02d}:{t//60000%60:02d}:{t//1000%60:02d},{t%1000:03d}"
def srt():
    Path('Lucida.srt').write_text(''.join(f'{i+1}\n{stamp(a*BEAT)} --> {stamp(b*BEAT)}\n{s}\n\n' for i,(a,b,s) in enumerate(cues)),encoding='utf-8-sig')
def draw(t,subtitles=True):
    cuts=[(0,intro,0),(16,zoom,.84),(32,pano,.93)]
    cuts.extend([(56,dual,1.13),(72,pro,1),(80,grade,.88),(88,live,.92),(96,optic,.88)])
    cuts.extend([(104,library,.9),(120,mark,.98),(128,export,1),(136,duet,1),(144,stack,1),(152,endcard,1.12)])
    i=0
    while i+1<len(cuts) and t>=cuts[i+1][0]+cuts[i+1][2]:i+=1
    d=Frame();cuts[i][1](d,t)
    if i+1<len(cuts):
        x,f,w=cuts[i+1]
        if t>=x-w:
            other=Frame();f(other,t);d.mix(other,rise(t,x-w,x+w))
    if subtitles:caption(d,t)
    return d
if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--start',type=int,default=0);p.add_argument('--end',type=int,default=N)
    p.add_argument('--out',default='Lucida.mp4');p.add_argument('--silent',action='store_true')
    p.add_argument('--clean',action='store_true');p.add_argument('--poster',type=float)
    a=p.parse_args()
    srt()
    if a.poster is not None:
        draw(a.poster/BEAT,False).save(a.out);sys.exit()
    args=['ffmpeg','-nostdin','-v','error','-y','-f','rawvideo','-pix_fmt','rgba','-s',f'{W}x{H}','-r',str(FPS),'-i','pipe:0']
    if not a.silent:args+=['-ss',str(a.start/FPS),'-i','assets/track.flac','-t',str((a.end-a.start)/FPS),'-c:a','aac','-b:a','256k']
    args+=['-map_metadata','-1','-vf','scale=out_color_matrix=bt709:out_range=tv,format=yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-c:v','libx264','-crf','16','-preset','veryfast','-threads','2','-movflags','+faststart',a.out]
    t0=time.monotonic();p=subprocess.Popen(args,stdin=subprocess.PIPE)
    try:
        for n in range(a.start,a.end):
            d=draw(n/(FPS*BEAT),not a.clean)
            p.stdin.write(d.buf.data)
            if (n-a.start)%120==0:print(n,round(time.monotonic()-t0,1),flush=True)
    finally:
        p.stdin.close()
        if p.wait():raise RuntimeError('FFmpeg export failed')
