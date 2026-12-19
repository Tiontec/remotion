"""Build the Mandarin mix and timed captions. No TTS model is needed to remix."""
from pathlib import Path
import subprocess as sp
import numpy as np
import scipy.signal as sig
import json, math, wave
from scipy.io.wavfile import write
RATE=48000
N=1885*800
rng=np.random.default_rng(1220)
out=Path('build')
out.mkdir(exist_ok=True)
def read(path,channels=1,filters='anull'):
    x=sp.check_output(['ffmpeg','-v','error','-i',str(path),'-map','0:a:0','-af',filters,'-ac',str(channels),'-ar',str(RATE),'-f','f32le','pipe:1'])
    return np.frombuffer(x,dtype='<f4').astype(float)
def ramp(x): return .5-.5*np.cos(np.pi*np.clip(x,0,1))
def db(v): return 10**(v/20)
def stamp(f):
    ms=round(f/60*1000)
    return f'00:00:{ms//1000:02},{ms%1000:03}'
music=read('assets/music.m4a',2).reshape(-1,2)[:N]
music=np.pad(music,((0,N-len(music)),(0,0)))
speech=np.zeros(N)
duck=np.zeros(N)
tt=np.arange(N)/800
srt=[];caps=[]
lines=Path('data/lines.txt').read_text().splitlines()
for i,a,b in json.loads(Path('data/dialog.json').read_text()):
    s=lines[i-1]
    src=Path(f'assets/vo/{i:02}.wav')
    with wave.open(str(src),'rb') as w:
        ratio=w.getnframes()/w.getframerate()/((b-a)/60)
    filt=f'highpass=f=78,equalizer=f=3000:t=q:w=1.1:g=1.5,atempo={max(.95,ratio):.6f},acompressor=threshold=0.10:ratio=3:attack=4:release=86'
    v=read(src,1,filt)
    v=v[:(b-a)*800]
    v*=db(-16.9)/np.mean(v*v)**.5
    v[:160]*=ramp(np.arange(160)/160)
    v[-400:]*=ramp(np.arange(400)[::-1]/400)
    speech[a*800:a*800+len(v)]+=v
    duck=np.maximum(duck,ramp((tt-a+15)/14)*ramp((b+20-tt)/21))
    items=[(a,b,s.rstrip('。'))]
    if i==5 and '，' in s:
        left,right=s.rstrip('。').rsplit('，',1)
        split=a+round((b-a)*124/218)
        items=[(a,split,left),(split,b,right)]
    for f,g,t in items:
        caps.append([f,g,t])
        srt.append(f'{len(caps)}\n{stamp(f)} --> {stamp(g)}\n{t}\n')
Path('data/captions.json').write_text(json.dumps(caps,ensure_ascii=False))
Path('build/Dance.srt').write_text('\n'.join(srt))
fx=np.zeros_like(music)
def add(f,v,p=0):
    offset=round(800*f)
    clip=fx[offset:offset+len(v)]
    clip+=v[:len(clip),None]*np.sqrt([1-p,1+p])
def tick(f,p=0,g=1,k=1):
    u=np.arange(int(RATE*.11))/RATE
    data=rng.normal(size=len(u))*.52*np.exp(-u*470)
    for amp,hz,fade in [(1,1300,95),(.54,2260,76),(.28,3150,150)]:
        data+=amp*np.sin(2*np.pi*hz*k*u)*np.exp(-u*fade)
    add(f,data*g*.125,p)
def sweep(f,d=.53,g=1,p=.7):
    t=np.arange(int(RATE*d))/RATE/d
    for side in [-1,1]:
        noise=rng.standard_normal(len(t))
        noise=sig.sosfilt(sig.butter(2,[200,3100],btype='band',fs=RATE,output='sos'),noise)
        env=(1-abs(t-.7)/np.where(t<.7,.7,.3))**1.8
        add(f-.7*d*60,noise*env*g*.12*(1+side*p*(t*2-1)),side*.94)
    u=np.arange(round(.29*RATE))/RATE
    add(f,.10*g*np.sin(2*np.pi*(56*u+1.75*(1-np.exp(-90*u))))*np.exp(-u*17))
for f in [14,55,111,153,208,249,333,387,416,430,451,472,513,554,609,651,720,748,830,914,969,1094,1128,1151,1219,1274,1357,1399,1440,1495,1538,1579,1606,1648,1662,1717,1759,1800]:
    tick(f,.41*np.sin(f*.124),1 if f in [208,748,830,1662,1717] else .54,1+np.sin(f)*.25)
for a,b in [(941,969),(1274,1302),(1357,1384)]:
    for n in range(10):tick(a+(b-a)*(n/10)**.74,(n-5)*.098,.20,1.3+n/23)
for f,k in [(55,.4),(151,.95),(333,.41),(387,1.21),(472,.83),(609,.65),(720,1.29),(830,.47),(914,.85),(1094,1.21),(1128,.86),(1151,.81),(1219,1.12),(1357,.64),(1440,1.1),(1518,.68),(1579,1.06),(1615,.53),(1662,.81),(1717,.89),(1759,.51)]:
    sweep(f,.57 if f!=1094 else .87,k)
# Keep the music master at native speed and lead with its actual stereo image.
# The spoken version adds a slow release and midrange space for the Mandarin narrator.
def deliver(name,y):
    write(out/(name+'.wav'),RATE,np.round(y*32766).astype('<i2'))
fade=(ramp(tt/1.2)*ramp((1885-tt)/7))[:,None]
fx*=fade
music*=fade
speech=.8*np.tanh(speech/.8)
theme=music*db(-4.2)
stereo=theme+fx
gain=min(1,.785/np.max(abs(stereo)))
deliver('mix',stereo*gain)
deliver('score',theme*gain)
deliver('ticks',fx*gain)
music=music*db((-9.8-9.4*duck)[:,None])
vocal=np.repeat(speech[:,None],2,axis=1)
master=music+vocal+fx
g=min(1,.775/np.max(abs(master)))
for name,y in [('narrated',master),('voice',vocal),('music',music),('foley',fx)]:
    deliver(name,g*y)
print('Music/voice gains',gain,g, 'samples',N)
