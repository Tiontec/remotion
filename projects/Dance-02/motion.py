"""Time-domain measurements, real tap samples & interactive follow response at 60 Hz."""
from math import exp, log
import numpy as np
def clamp(a,lo=0.,hi=1.):
    return min(max(a,lo),hi)
def unit(f,a,b):
    return clamp((f-a)/(b-a))
def step(f,a,b):
    x=unit(f,a,b)
    return x*x*(3-2*x)
def fast(f,a,b):
    x=unit(f,a,b)
    return 1-(1-x)**4
def mix(a,b,t):
    return a+(b-a)*t
def profile(id,begin,end):
    t,_,s,*_=np.loadtxt(f'data/flow{id}.csv').T
    z=np.cumprod(s)
    keep=(t>=begin-.02)&(t<end)
    v=z[keep]
    return t[keep]-begin,(v-v[:2].mean())/(v[-2:].mean()-v[:2].mean())
tap=profile(0,17.46,18.31)
drag=profile(1,8.005-1.58,8.005+7/60+.58-1.58)
tapSamples=np.loadtxt('data/sim.csv')
push,pull=[tapSamples[tapSamples[:,0]==i,2] for i in (.5,3)]
def read_tap(f):
    a,b=(push,1034) if f<1116 else (pull,1116)
    return float(a[int(clamp(f-b,0,len(a)-1))])
def measured(f,gesture):
    if gesture:
        t=(f-1254)/360
        return (float(np.interp(t*60,range(8),[.5,.7,1,1.6,2.6,4.5,7.4,9])),clamp(np.interp(t,*drag)))
    return (3 if f>=264 else .5,clamp(np.interp((f-264)/360,*tap)))
def dial_table():
    # Matches ZoomMotion.follow. Input is a scripted gesture after mapping to zoom targets.
    ans=[];cam=dial=1.;vel=0.
    for f in range(1219,1441):
        dest=exp(log(1.32)*step(f,1222,1269)+log(4.75/1.32)*step(f,1274,1298)+log(6/4.75)*step(f,1321,1357)+log(1/6)*step(f,1357,1389))
        for _ in range(4):
            h=1/240
            dial=dest*exp(log(dial/dest)*exp(-h/.026))
            if abs(dial-dest)<dest*.0002:dial=dest
            gap=dial-cam
            if not gap:
                vel=0.
                continue
            a,b=(7.3,48) if gap>0 else (11,35)
            v=gap*clamp(vel/gap,0,b)
            slow=(b*gap-v)*exp(-a*h)/(b-a)
            rapid=(v-a*gap)*exp(-b*h)/(b-a)
            nex=clamp(dial-slow-rapid,min(cam,dial),max(cam,dial))
            cam=clamp(nex,cam*exp(-18*h),cam*exp(18*h))
            vel=a*slow+b*rapid if cam==nex else (18*cam if gap>0 else -18*cam)
        if dial==dest and abs(cam-dest)<=dest*.00065:
            cam=dest;vel=0.
        ans.append([dest,dial,cam])
    return np.array(ans)
dialValues=dial_table()
def follow(f):
    return dialValues[int(clamp(f-1219,0,len(dialValues)-1))]
def zstring(v):
    return f'{v:.1f}'.removesuffix('.0')+'×'

