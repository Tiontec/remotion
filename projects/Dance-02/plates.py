"""Camera registration, perspective, aperture and optical materials for the second cut."""
from art import *
from device import matrix
from functools import lru_cache

def project(cx,cy,yaw,pitch,roll=0,z=0,s=1,focus=1910):
    # Local XY coordinates live on a physical plane, rotated about a common pivot.
    # Project every layer with the same focal length. Positive Z faces the camera.
    m=matrix(yaw,pitch,roll)
    mat=np.copy(m)
    mat[:,:2]*=s
    mat[:,2]*=z
    d=np.array([0.,0.,1.])-mat[2]/focus
    h=np.stack((mat[0]+cx*d,mat[1]+cy*d,d))
    G.c.concat(sk.Matrix.MakeAll(*(h/h[2,2]).ravel()))

def card(x,y,w,h,tilt,depth):
    save()
    if abs(tilt)<.0001:return
    project(x+w/2,y+h/2+(max(0,tilt)*80 if h>500 else 0),-tilt*27,tilt*12,tilt*-7,depth*tilt,1-abs(tilt)*.09,2170)
    move(-x-w/2,-y-h/2)
    for j in range(6,0,-1):
        pad=j*4*abs(tilt)
        panel(x-pad,y+pad*.8,w+pad*2,h+pad*1.6,0x010009,.078,26+pad)
    panel(x,y+9*abs(tilt),w,h,0x837CA4,.8,24)
    panel(x,y+4*abs(tilt),w,h,0xD6D2EB,.88,24)
    panel(x,y,w,h,ink,1,24)

def stripsheen(x,y,w,h,f,a=1):
    if a<=0:return
    save();clip(x,y,w,h,24)
    k=x-270+(w+720)*f
    panel(x,y,w,h,linear(k-205,y,k+215,y+h*.5,[(pale,0),(pale,.035*a),(0xEEF2FF,.22*a),(pale,0)],[0,.49,.65,1]))
    reset()

@lru_cache(None)
def phonescreen():
    from PIL import Image
    with Image.open('assets/screen.png') as src:
        assert src.size==(1179,2556)
        return src.convert('RGBA').tobytes()

def pill(f,z,y=1065):
    # Match the ten positions in screen.png. Use the artwork as a texture when its state is 1x.
    # Else draw the real positions at the 1179-point source scale with new active labels.
    x=540
    lift=1-step(f,974,1026)
    save()
    project(x,y,-lift*24,lift*8,-lift*6,lift*72,.875-.14*lift)
    move(-553.5,-78)
    panel(0,14,1107,156,ink,.32,78)
    panel(0,0,1107,156,linear(0,0,0,156,[(0x302F32,.98),(0x18181B,.968),(0x222123,.99)],[0,.24,1]),1,78)
    panel(1,1,1105,154,0xD5D3DE,.36,77,2.6)
    keys=[.5,1,2,3,5,10,15,20,25,30]
    loc=[61,184,306,411,517,623,729,834,939,1045]
    u=step(f,1034,1046)-step(f,1116,1128)
    pos=mix(loc[0],loc[3],u)
    circ(pos,78,55,0x060609,.74)
    circ(pos,78,55,pale,.14,1.15)
    for v,xx in zip(keys,loc):
        active=z==v
        c=sun if active else pale
        word='0.5' if v==.5 else str(v)
        if active:word+='×'
        middle(xx,91,word,35.5 if v==.5 and active else 38,c,'s')
    if f>=1034:
        t=unit(f,1034 if f<1116 else 1116,1059 if f<1116 else 1141)
        burst(loc[3] if f<1116 else loc[0],78,t,sun,145)
    reset()

def folds(f,u):
    # A moving, layered light field, behind the glass edge only.
    if u<=0:return
    v=(f-1579)/305
    glow(300+140*sin(6*v),744,913,0x7263BD,.56*u)
    glow(1023,630-400*v,630,0x444996,.37*u)
    for j in range(3):
        y=290+245*j+58*sin(6*v+j)
        c=sk.Path(); c.moveTo(-55,y+296)
        c.cubicTo(125,y+636,460,y+591,659,y+120)
        c.cubicTo(836,y-299,887,y-303,1155,y-568); c.lineTo(1170,1500);c.lineTo(-55,1500);c.close()
        G.c.drawPath(c,linear(235,y+280,685,y+715,[(0xA1A6FF,.12*u),(0x242343,.38*u),(ink,0)]))
        G.c.drawPath(c,brush(ice,.12*u,1.6))
    glow(1020,1430,840,0x201A39,.8*u)

@lru_cache(None)
def contour():
    # Trace the supplied icon, not an approximate roundrect. Interpolate by polar angle
    # so the contour sampling stays accurate even along the almost-horizontal edge.
    from PIL import Image
    from scipy.ndimage import gaussian_filter1d
    with Image.open('assets/icon.jpg') as photo:
        w,h=photo.size
        edge=np.array(photo).max(axis=2)>80
    yt=np.arange(h);xt=np.arange(w)
    coords=np.vstack((np.c_[edge.argmax(1),yt],np.c_[w-1-edge[:,::-1].argmax(1),yt],
                      np.c_[xt,edge.argmax(0)],np.c_[xt,h-1-edge[::-1].argmax(0)]))
    vec=coords-[w/2,h/2]
    ang=np.arctan2(vec[:,1],vec[:,0])
    rho=np.linalg.norm(vec,axis=1)
    a=np.linspace(-pi,pi,1024,endpoint=False)
    r=gaussian_filter1d(np.interp(a,ang,rho,period=2*pi),1.85,mode='wrap')-3.6
    rim=sk.Path()
    rim.addPoly(list(map(tuple,np.c_[np.cos(a)*r,np.sin(a)*r])),True)
    return rim

def icon_material(f,part,t,displace):
    # Units are source pixels. Centre, optical barrel and iris use separate depths.
    if part==0:
        shape=contour()
        for k in range(5,0,-1):
            save();move(-k*3.4*t,k*5.6*t)
            G.c.drawPath(shape,brush([0,0x9CA2BF,0x39394E,0x28283F,0x403E55,0xA4A5CF][k],t))
            reset()
        save();G.c.clipPath(shape,doAntiAlias=True)
        draw('assets/icon.jpg',-598.5,-605,1197,1210)
        if t>0:
            t=min(1,t*5)
            circ(0,-20,411,0x131329,t)
            circ(0,-20,407,0x8E91B7,.66*t,5)
            circ(0,-20,390,radial(0,-20,390,[(0x6052AC,.74*t),(0x141328,.7*t),(0x040413,.5*t)]))
            for rr in [179,257,380]:
                circ(0,-20,rr,ice,.3*t,2.6)
        k=displace*3200-1610
        panel(-600,-610,1200,1220,linear(k-270,-480,k+331,-180,[(pale,0),(pale,.22*(1-displace)),(pale,0)]))
        reset()
    else:
        radius=[0,417,318,110][part]
        if t<=.0002:return
        for n in range(7,0,-1):
            save();move(-n*5*t,4*n*t)
            colr=[0,0xEAD7A8,0xB3A9C8,0x2B2A3C,0x363553,0x191831,0x29243B,0xB2B7E6][n]
            circ(0,-20,radius,colr,t);reset()
        save();scale(1,.962);clipcircle(0,-21,radius)
        scale(1,1/.962);draw('assets/icon.jpg',-598.5,-605,1197,1210,1)
        if part<3:
            t=min(1,t*6)
            rr=[0,313,107][part]
            circ(0,-20,rr,0x080817,t)
            circ(0,-20,rr-9,0x45467B,.91*t,6)
        reset()

def emblem(f,x,y,size,split,angle,rot):
    s=size/1197
    for part,z in enumerate([-350,-9,288,489]):
        a=split
        save();project(x,y,angle,-19*a,rot,z*s*a,s,2030)
        if part==0:
            for j in range(1,6):
                save();move(-11*j*split,16*j);scale(1+j*.018)
                G.c.drawPath(contour(),brush(0x000010,.09));reset()
        icon_material(f,part,a,step(f,1711,1794));reset()

