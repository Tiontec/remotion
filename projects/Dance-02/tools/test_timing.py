"""Confirm the numerical claims on screen without requiring an iPhone, simulator or GPU."""
import sys,os,json
from pathlib import Path
root=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(root))
os.chdir(root)
import numpy as np
from motion import profile,push,pull,dialValues
from scipy.io.wavfile import read
values=[]
for x,y in [(17.46,18.31),(15.078,15.81),(15.845,16.56),(19.11,19.76),(19.817,20.46),(20.482,21.25),(22.117,22.83)]:
    t,v=profile(0,x,y)
    values.append(round(float(1000*(np.interp(.9,v,t)-np.interp(.1,v,t))),1))
print('7 measured intervals, ms',values)
assert round(np.median(values))==335
for v,expected in [(push,333),(pull,283)]:
    norm=(v-v[0])/(v[-1]-v[0])
    a,b=[np.flatnonzero(norm>=x)[0] for x in (.1,.9)]
    assert round(1000*(b-a)/60)==expected
    print('Simulation',b-a,'frames at 60 Hz,',expected,'ms')
assert np.all(np.isfinite(dialValues))
assert np.all(dialValues>=1-1e-6) and np.all(dialValues<=6+1e-6)
assert np.argmax(dialValues[:,0])<=np.argmax(dialValues[:,1])<np.argmax(dialValues[:,2])
print('Dial and camera reversal is ordered.')
d=json.loads(Path('data/captions.json').read_text())
assert all(a<b and (not i or a>=d[i-1][1]) for i,(a,b,l) in enumerate(d)) and d[-1][1]<=1885
print(len(d),'caption cues with no overlap.')
def q(name):
    sr,v=read('build/'+name+'.wav')
    assert sr==48000 and v.shape==(1885*800,2)
    return v.astype('int32')
for track,parts in [('mix',['score','ticks']),('narrated',['music','foley','voice'])]:
    err=abs(q(track)-sum(q(p) for p in parts)).max()
    assert err<=2
    print(track,'stem quantisation error',err,'PCM unit(s)')

