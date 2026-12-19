"""Independent MP4, audio, timeline and decoded-frame checks for the 60 fps master."""
import argparse, json, subprocess as sp, re, os, sys, math
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw
from scipy.io import wavfile
from scipy.signal import correlate
ap=argparse.ArgumentParser()
ap.add_argument('mp4',type=Path)
ap.add_argument('--out',type=Path,default=Path('build/checks'))
args=ap.parse_args()
m=args.mp4.resolve()
out=args.out.resolve()
os.chdir(Path(__file__).resolve().parents[1])
out.mkdir(exist_ok=True,parents=True)
def cmd(*args):
    return sp.check_output(list(args))
report={}
def log(k,v):
    report[k]=v
    print(k,v,flush=True)
streams=json.loads(cmd('ffprobe','-loglevel','error','-show_streams','-of','json',m))['streams']
v,a=streams
assert v['codec_name']=='h264' and a['codec_name']=='aac' and v['pix_fmt']=='yuv420p'
assert a['channels']==2 and a['sample_rate']=='48000'
assert v['width']==1080 and v['height']==1440 and v['r_frame_rate']=='60/1'
assert int(v['nb_frames'])==2502
for stream in streams:
    assert abs(float(stream['duration'])-41.7)<.001 and abs(float(stream['start_time']))<1e-5
with m.open('rb') as file:
    head=file.read(2**20)
    assert 0<head.find(b'moov')<head.find(b'mdat')
log('streams','1080x1440, 60 fps, H.264 4:2:0, 2502 frames, AAC stereo 48k, 41.700s, faststart')
pts=cmd('ffprobe','-v','error','-select_streams','v:0','-show_entries','packet=pts_time','-of','csv=p=0',m)
pts=np.sort(np.fromstring(pts.decode(),sep='\n'))
assert len(pts)==2502 and np.max(abs(pts-np.arange(2502)/60))<1e-5
log('timestamps','constant, no missing or repeated presentation times')
sr,wave=wavfile.read('build/mix.wav')
y=np.frombuffer(cmd('ffmpeg','-v','error','-i',m,'-map','0:a:0','-f','f32le','-'),'<f4').reshape(-1,2)
assert len(wave)<=len(y)<=len(wave)+1024
assert np.min(np.std(y,axis=0))>.01
lags=[]
for time in [.45,20.,40.]:
    idx=round(time*sr)
    ref=wave[idx:idx+sr].mean(1)
    take=y[idx-3000:idx+sr+3000].mean(1)
    corr=correlate(take,ref,mode='valid',method='fft')
    k=np.argmax(corr)
    coef=np.corrcoef(ref,take[k:k+sr])[0,1]
    assert coef>.94 and abs(k-3000)<=4
    lags.append([time,int(k-3000),round(float(coef),5)])
log('time_s, audio_lag_samples, correlation',lags)
r=sp.run(['ffmpeg','-hide_banner','-nostats','-i',m,'-map','0:a:0','-af','ebur128=peak=true','-f','null','-'],stderr=sp.PIPE)
r.check_returncode()
summary=r.stderr.decode().split('Summary:')[-1]
peak=float(re.search(r'Peak:\s*(-?[\d.]+) dBFS',summary)[1])
log('loudness_lufs',float(re.search(r'I:\s*(-?[\d.]+) LUFS',summary)[1]))
log('true_peak_dbtp',peak)
assert peak<=-1.
# One full decode, checking temporal changes, contact board and adjacent frames.
seams=[165,194,210,264,490,614,864,987,1034,1135,1230,1446,1484,1581,1655,1857,1982,2254,2314,2471]
hero=[34,143,190,311,387,559,722,945,1063,1180,1372,1484,1554,1623,1714,1807,1914,2028,2183,2417]
wanted=set(seams+hero+[i-1 for i in seams]+[2501])
W,H=252,336
q=sp.Popen(['ffmpeg','-v','error','-xerror','-i',m,'-map','0:v:0','-vf',f'scale={W}:{H}','-pix_fmt','rgb24','-f','rawvideo','pipe:1'],stdout=sp.PIPE)
thumbs={}
delta=[]
prev=None
for f in range(2502):
    a=np.frombuffer(q.stdout.read(W*H*3),dtype=np.uint8).reshape(H,W,3)
    if f in wanted:thumbs[f]=Image.fromarray(a)
    v=a.astype('int16')[::2,::2]
    if prev is not None:delta.append(float(abs(v-prev).mean()))
    prev=v
assert q.stdout.read()==b'' and q.wait()==0
log('largest_changes_frame_and_mean_absolute_rgb',[[int(i+1),round(delta[i],2)] for i in np.argsort(delta)[-10:][::-1]])
log('mean_change_on_seams',[[k,round(delta[k-1],2)] for k in seams])
def sheet(stills,cols,name):
    im=Image.new('RGB',(cols*W,math.ceil(len(stills)/cols)*(H+22)),(27,23,34))
    d=ImageDraw.Draw(im)
    for i,(k,v) in enumerate(stills):
        x=i%cols*W; y=i//cols*(H+22)
        d.text((x+12,y+5),str(k),fill='#fff8ea')
        im.paste(v,(x,y+22))
    im.save(out/name,quality=94)
sheet([(k,thumbs[k])for k in hero],4,'board.jpg')
for i in range(4):
    tiles=[]
    for k in seams[5*i:5*i+5]:
        tiles.extend([(k-1,thumbs[k-1]),('50% overlay',Image.blend(thumbs[k-1],thumbs[k],.50)),(k,thumbs[k])])
    sheet(tiles,3,'seams-%d.jpg'%i)
thumbs[2501].save(out/'end.png')
(out/'report.json').write_text(json.dumps(report,indent=2))
print('All technical checks passed')
