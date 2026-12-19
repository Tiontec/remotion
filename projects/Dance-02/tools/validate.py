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
v,a=streams[:2]
voiced=len(streams)==3
if voiced:
    assert streams[2]['codec_name']=='mov_text'
    assert streams[2]['tags']['language']=='zho'
    assert 30<float(streams[2]['duration'])<31.42
    log('soft_captions',streams[2]['tags'])

assert v['codec_name']=='h264' and a['codec_name']=='aac' and v['pix_fmt']=='yuv420p'
assert a['channels']==2 and a['sample_rate']=='48000'
assert v['width']==1080 and v['height']==1440 and v['r_frame_rate']=='60/1'
assert int(v['nb_frames'])==1885
for stream in streams[:2]:
    assert abs(float(stream['duration'])-1885/60)<.001 and abs(float(stream['start_time']))<1e-5
with m.open('rb') as file:
    head=file.read(2**20)
    assert 0<head.find(b'moov')<head.find(b'mdat')
log('streams','1080x1440, 60 fps, H.264 4:2:0, 1885 frames, AAC stereo 48k, 31.417s, faststart')
pts=cmd('ffprobe','-v','error','-select_streams','v:0','-show_entries','packet=pts_time','-of','csv=p=0',m)
pts=np.sort(np.fromstring(pts.decode(),sep='\n'))
assert len(pts)==1885 and np.max(abs(pts-np.arange(1885)/60))<1e-5
log('timestamps','constant, no missing or repeated presentation times')
sr,wave=wavfile.read('build/narrated.wav' if voiced else 'build/mix.wav')
y=np.frombuffer(cmd('ffmpeg','-v','error','-i',m,'-map','0:a:0','-f','f32le','-'),'<f4').reshape(-1,2)
assert len(wave)<=len(y)<=len(wave)+1024
assert np.min(np.std(y,axis=0))>.01
lags=[]
for time in [.45,7.25,15.,23.3,29.45]:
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
seams=[124,153,208,355,387,472,609,720,748,830,914,969,1052,1094,1219,1357,1440,1579,1645,1759]
hero=[40,142,160,290,430,522,663,796,860,993,1105,1154,1216,1310,1471,1538,1619,1665,1723,1844]
wanted=set(seams+hero+[i-1 for i in seams]+[1884])
W,H=252,336
q=sp.Popen(['ffmpeg','-v','error','-xerror','-i',m,'-map','0:v:0','-vf',f'scale={W}:{H}','-pix_fmt','rgb24','-f','rawvideo','pipe:1'],stdout=sp.PIPE)
thumbs={}
delta=[]
prev=None
for f in range(1885):
    a=np.frombuffer(q.stdout.read(W*H*3),dtype=np.uint8).reshape(H,W,3)
    if f in wanted:thumbs[f]=Image.fromarray(a)
    v=a.astype('int16')[::2,::2]
    if prev is not None:delta.append(float(abs(v-prev).mean()))
    prev=v
assert q.stdout.read()==b'' and q.wait()==0
assert sum(np.isclose(delta,0))<4
log('identical_decoded_neighbors',int(sum(np.isclose(delta,0))))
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
thumbs[1884].save(out/'end.png')
(out/'report.json').write_text(json.dumps(report,indent=2))
print('All technical checks passed')

