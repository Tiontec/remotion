"""Build the Mandarin mix and timed captions. No TTS model is needed to remix."""
from pathlib import Path
import subprocess as sp
import numpy as np
import scipy.signal as sig
import json, math, wave
from scipy.io.wavfile import write
RATE=48000
N=2502*800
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
music=read('assets/bgm.mp3',2,'highpass=f=29,equalizer=f=1600:t=q:w=0.86:g=-2.5').reshape(-1,2)[:N]
speech=np.zeros(N)
duck=np.zeros(N)
tt=np.arange(N)/800
srt=[];caps=[]
for i,line in enumerate(Path('data/lines.txt').read_text().splitlines(),1):
    a,b,s=line.split('|');a=int(a);b=int(b)
    src=Path(f'assets/vo/{i:02}.wav')
    with wave.open(str(src),'rb') as w:
        ratio=w.getnframes()/w.getframerate()/((b-a)/60)
    filt=f'highpass=f=78,equalizer=f=3000:t=q:w=1.1:g=1.5,atempo={max(.95,ratio):.6f},acompressor=threshold=0.10:ratio=3:attack=4:release=86'
    v=read(src,1,filt)
    v*=db(-17.4)/np.mean(v*v)**.5
    v[:160]*=ramp(np.arange(160)/160)
    v[-400:]*=ramp(np.arange(400)[::-1]/400)
    speech[a*800:a*800+len(v)]+=v
    duck=np.maximum(duck,ramp((tt-a+12)/11)*ramp((b+15-tt)/16))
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
for f in [16,39,70,117,211,264,319,490,513,536,567,638,691,785,863,940,1034,1135,1236,1282,1407,1531,1562,1609,1655,1757,1857,1951,2059,2183,2355,2448]:
    tick(f,.38*np.sin(f*.124),.92 if f in [264,1034,1135] else .58,1+np.sin(f)*.25)
for a,b in [(1255,1294),(1724,1766),(1844,1908)]:
    for n in range(10):tick(a+(b-a)*(n/10)**.74,(n-5)*.1,.21,1.3+n/23)
for f,k in [(70,.4),(194,.87),(444,.34),(490,1.13),(614,.68),(863,.55),(987,1.25),(1220,.88),(1484,1.15),(1531,.7),(1578,.83),(1655,1.08),(1857,.46),(1982,1.1),(2129,.61),(2254,.81),(2355,.72)]:
    sweep(f,.57 if f!=1484 else .86,k)
# The supplied master becomes about 9 dB louder at the drop.
level=-9.8-8.0*ramp((tt-477)/11)-5.6*duck
music=music*db(level[:,None])
speech=.83*np.tanh(speech/.83)
mix=music+fx+speech[:,None]
mix*=ramp((2502-tt)/10)[:,None]
master_gain=min(1.1,.82/np.max(abs(mix)))
mix*=master_gain
gain=master_gain*ramp((2502-tt)/10)[:,None]
fx*=gain
speech=np.repeat(speech[:,None],2,axis=1)*gain
music*=gain
print('Stereo RMS',20*np.log10(np.mean(mix**2)**.5),'peak',np.max(abs(mix)))
for name,y in [('mix',mix),('foley',fx),('voice',speech),('music',music)]:
    write(out/(name+'.wav'),RATE,np.round(y*32766).astype('<i2'))
