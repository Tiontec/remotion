"""First-person flight down an instrument barrel built from arced rails, gates and timing marks."""
from art import *
from functools import lru_cache
from math import radians
from scipy.interpolate import CubicSpline

def route(z):
    # Camera travels in world units. Use the same spline for the barrel centreline.
    return np.stack([1.65*np.sin(z*.16-.75),1.18*np.sin(z*.20+.24),np.broadcast_to(z,np.shape(z))],-1)
zz=np.linspace(-4,74,2000)
odometer=np.cumsum(np.r_[0,np.linalg.norm(np.diff(route(zz),axis=0),axis=1)])
speed=CubicSpline([1435,1464,1484,1531,1578,1610,1658],[1.,3.,7.,28.,51.,65.,74.],bc_type='natural')
ringsZ=np.arange(5,67,2.38)
theta=np.arange(129)/128*2*pi
def world(z,a,r):
    return route(z)+np.stack([r*np.sin(a),-r*np.cos(a),np.zeros_like(a)],-1)
geos=[]
for i,z in enumerate(ringsZ):
    t=i*.23
    radius=2.36+.20*sin(z*.65)
    ticks=np.arange(64)*pi/32+t
    arcs=np.stack([world(z,t+theta,radius),world(z+.37,t+theta,radius+.13),world(z+.46,t+theta,radius+.20)])
    tt=np.stack([world(z,ticks,radius+.01),world(z,ticks,radius-np.where(np.arange(64)%8==0,.44,.152))],1)
    railang=np.arange(16)*pi/8+t
    rails=np.stack([world(z,railang,2.92),world(z+2.38,railang+.23,2.92)],1)
    geos.append(np.vstack([arcs.reshape(-1,3),tt.reshape(-1,3),rails.reshape(-1,3)]))
geos=np.array(geos)
def norm(a): return a/np.linalg.norm(a)
def camera(f):
    u=step(f,1462,1618)
    t=np.interp(speed(f),odometer,zz)
    pos=route(t)
    pos[0]+=.38*sin(.35*t)*u;pos[1]+=.5*sin(.31*t+.5)
    forward=norm(route(t+4.65)-pos)
    ax=norm(np.cross([0,1,0],forward));ay=np.cross(forward,ax)
    angle=.52*sin(u*3.6*pi-.41)+.26*sin(u*6*pi)
    R=np.stack([ax*cos(angle)+ay*sin(angle),-ax*sin(angle)+ay*cos(angle),forward])
    return pos,R
def buildflight(f):
    pos,R=camera(f)
    bg(0x080712)
    dest=(route(74)-pos)@R.T
    ax,ay=np.clip(540+656*dest[0]/max(6,dest[2]),160,912),np.clip(720+656*dest[1]/max(6,dest[2]),420,1020)
    glow(ax,ay,894,0x6045A1,.59)
    glow(ax,ay,348,sun,.63)
    circ(ax,ay,31+step(f,1562,1632)*83,0xFFF3BB)
    # The geometry is ordered by arc length. Distant planes are painted first.
    ids=np.where((ringsZ>pos[2]+.45)&(ringsZ<pos[2]+23))[0][::-1]
    if not len(ids):return
    p=(geos[ids]-pos)@R.T
    xy=p[:,:,:2]*656/np.maximum(.19,p[:,:,2:3])+[540,720]
    pulse=beat(f,5)
    for j,i in enumerate(ids):
        dist=ringsZ[i]-pos[2]
        energy=min(1.,1.45-dist/18)*step(dist,.5,1.15)
        if energy<=0: continue
        c=sun if i%3==0 else (ice if i%2==0 else 0xE4E3FD)
        v=xy[j]
        rim,back,lip=v[:129],v[129:258],v[258:387]
        cues=v[387:515]
        rail=v[515:]
        w=min(95.,155/dist)
        # Depth-guides, extruded rims and intermittent luminous inserts.
        points(rail,0x7367C3,.6*energy,max(1.,w*.14),True)
        points(rail.reshape(-1,4,2)[:,:2].reshape(-1,2),0xB4ADF0,.47*energy,2.4,True)
        path([*lip,*rim[::-1]],0x19172B,energy)
        path(lip,c,.44*energy,max(1.3,w*.036))
        path(back,0x53488A,.78*energy,w*.18)
        if i%2==0:
            path(rim,c,.16*energy,w*.64)
        path(rim,c,energy,w*.105)
        points(cues,c,.96*energy,max(1.5,w*.084),True)
        for ii in range(0,128,32):
            path(rim[ii:ii+13],c,.8*energy,max(2.2,w*(.21+.14*pulse)))
            path(rim[ii:ii+13],0xFFFCF5,.96*energy,max(1.35,w*.06))
        if dist<10:
            for idx in [0,32,64,96]:
                x,y=rim[idx]
                if -46<x<1126 and -48<y<1488:
                    glow(x,y,w*1.42,c,.55*energy)

# 8 subframes on fast moves. Gamma-decode into a compact accumulator before normalization.
toLin=np.rint((np.arange(256)/255.)**2.2*7800).astype('uint16')
toGamma=np.clip(255*(np.arange(65536)/(8*7800.))**(1/2.2)+.5,0,255).astype('uint8')
def expose(f):
    old=G.__dict__.copy()
    full=G.w>=720
    n=8 if full else 1
    start(min(840,G.w))
    if n==8:
        accum=np.zeros_like(G.buf,dtype='uint16')
        for dt in (np.arange(8)/8-.4375)*(.36+.13*step(f,1484,1522)):
            buildflight(f+dt)
            accum+=toLin[G.buf]
        result=toGamma[accum]
    else:
        buildflight(f)
        result=G.buf
    G.__dict__.update(old)
    draw(arrimage(result))
def tunnel_entry(f):
    u=unit(f,1422,1484)**2.4
    x=mix(744,540,step(f,1422,1484));y=mix(563,720,step(f,1422,1484))
    r=56+934*u
    save();clipcircle(x,y,r)
    if f<1446:
        circ(x,y,r,ink,step(f,1422,1446))
    else:
        expose(f)
        circ(x,y,r,ink,1-step(f,1446,1463))
    reset()
    circ(x,y,r,sun,1,5)
    a=np.arange(92)*pi/46
    points(pairs(x,y,r+8,f*.022,a,np.where(np.arange(len(a))%6==0,-40,-17)),sun,step(f,1422,1442),3.2,True)
def flight(f):
    expose(f)
    enter=step(f,1484,1505)*(1-step(f,1578,1628))
    if enter>0:
        panel(0,0,1080,476,linear(0,0,0,476,[(ink,.89*enter),(ink,.62*enter),(ink,0)]))
        label(66,113,'澄影的跟随顺序',34,pale,a=enter)
        for i,(word,on) in enumerate([('手指',1484),('刻度',1531),('画面',1562)]):
            a=enter*fast(f,on,on+17)
            label(60+i*352,282+(1-a)*30,word,114,sun if i==1 else pale,a=a)
            if i>0:label(60+i*352-101,269,'→',74,pale,a=a)
    if f>1580:
        from shots import dial_demo
        pos,R=camera(f)
        dest=(route(74)-pos)@R.T
        ax=np.clip(540+656*dest[0]/max(6,dest[2]),160,912)
        ay=np.clip(720+656*dest[1]/max(6,dest[2]),420,1020)
        u=step(f,1580,1630)
        x=mix(ax,578,u);y=mix(ay,584,u)
        r=6+1005*unit(f,1580,1655)**2.14
        save();clipcircle(x,y,r);dial_demo(f);reset()
        circ(x,y,r,sun,.99,6)
        circ(x,y,r+12,pale,.4,3)

