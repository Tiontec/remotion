"""Edit in frames. Frames arrive exactly on the measured accents in data/cues.json."""
from valley import *
from plates import card, stripsheen, pill, phonescreen
from device import Device
from functools import lru_cache

@lru_cache(maxsize=2)
def gear(w):return Device(w)

def pose(f):
    u=fast(f,0,96);v=step(f,104,168);q=unit(f,158,198)
    yaw=mix(-41,-16,u)+v*16;pitch=mix(23,13,u)-13*v
    roll=mix(-26,-12,u)+12*v
    s=18.3+18*(1-u)+6*v+51*q**3
    anch=(mix(23,14.28,v),mix(25,14.28,v),8.114)
    off=(mix(535,540,v),mix(913,688,v))
    return gear(G.w).draw(f/60,yaw,pitch,roll,s,anch,off)

def hero(f):
    if G.w<800 or not (0<=f<27 or 115<f<167 or 168<=f<202):
        return pose(f)
    # Short exposure only when the handset barrels toward the viewer or turns.
    # The frames are premultiplied by the MSAA resolve, so RGB and alpha travel together.
    central=pose(f)
    edge=.155 if f<168 else .21
    return ((pose(f-edge).astype('uint16')+central+pose(f+edge)+1)//3).astype('uint8')

def intro(f):
    dark(f,1.)
    exit=step(f,113,153)
    glow(550,632,740,ice,.12)
    for i,r in enumerate([456,527,604]):
        arc(540,846,r,193+f*.23+i*18,318+f*.23+i*18,ice,.37,1.7)
    pts=pairs(540,852,552,f*.0017,np.arange(178)*pi/89,np.tile([30,9,12,9],45)[:178])
    points(pts,ice,.53,2.6,True)
    # Product hero pass. Clip at the perimeter of the aperture during the handoff.
    draw(arrimage(hero(f)))
    panel(0,1020,1080,420,linear(0,1020,0,1440,[(ink,0),(ink,.36),(ink,.92)]))
    panel(0,0,1080,558,linear(0,0,0,558,[(ink,.65),(ink,.29),(ink,0)]))
    if f<154:
        save();move(0,-exit*490)
        header(f,'','相机动效拆解','iPhone 14 Pro')
        letters(f,-18,58,330,'丝滑',234,pale,'c',-7,4,34)
        letters(f,6,516,330,'变焦',234,sun,'c',-7,5,34)
        ruler(73,399,939,31,80,pale,.55)
        cursor=73+939*step(f,8,94)
        panel(cursor-4,386,9,58,sun,1,4)
        reset()
    if f>125:
        r=155+333*unit(f,158,198)**3
        amt=step(f,145,162)*(1-step(f,197,216))
        for k in [0,90,180,270]:
            a=k+70*step(f,125,201)
            arc(540,688,r,a+8,a+68,sun,amt,5)
        circ(540,688,r*.84,sun,.42*amt,2)
    if f>=165:
        r=4+990*unit(f,165,210)**2.58
        save();clipcircle(540,688,r);evidence(f,False);reset()
        circ(540,688,r,sun,1,7)
        circ(540,688,r+15,pale,.5,2)

def slideTag(x,y,text,c):
    wid=length(text,29)+44
    panel(x,y-41,wid,56,ink,.86,27)
    circ(x+22,y-12,5,c)
    label(x+34,y-2,text,29,pale)
def measure_lines(f,value):
    # Shared progress scale; the selector and the estimated field change run independently.
    for i,(name,v,tint,display) in enumerate([('转盘',(value[0]-.5)/8.5,sun,zstring(value[0])),('画面',value[1],ice,f'{int(value[1]*100)}%')]):
        y=958+i*136
        label(66,y+18,name,41,tint)
        line(215,y,837,y,pale,.18,6)
        ruler(215,y+18,622,18,50,pale,.4)
        x=215+622*v
        if x>215:line(215,y,x,y,tint,1,7)
        circ(x,y,12,tint)
        glow(x,y,38,tint,.53)
        label(1010,y+18,display,57,tint,'s',1)
    label(66,1199,'画面进度按成片的局部尺度变化估算',27,muted)
def evidence(f,gesture):
    t=G.frame
    f=(1254+(t-941)*1.5) if gesture else 264+(t-208)*1.5
    dark(f,.7)
    z,prog=measured(f,gesture)
    movein=0 if not gesture else 1-fast(t,878,925)
    save();move(0,movein*420)
    header(f,'02' if gesture else '01','iPhone 14 Pro  ·  录屏观察','DIAL' if gesture else 'TAP')
    label(62,248,'0.5×',136,pale,'s',ls=-4)
    arrow=step(f,1230 if gesture else 203,1293 if gesture else 264)
    ln=72+arrow*62
    line(377,201,377+ln,201,pale,1,9)
    path([(377+ln-32,170),(377+ln,201),(377+ln-32,232)],pale,1,9)
    label(548,249,'9×' if gesture else '3×',151,sun,'s',ls=-4)
    label(1011,194,'慢放 4 倍',38,pale,'c',1)
    label(1011,244,'1 / 4  SPEED',24,muted,'m',1)
    index=int(clamp(12+(f-1254)//6 if gesture else 13+(f-264)//6,0,57))
    folder='assets/film/'
    x0,y0=64,296
    tilt=(1-step(t,877,943)) if gesture else (1-step(t,132,214))-.55*step(t,319,371)
    card(x0,y0,952,536,tilt,132)
    save();clip(x0,y0,952,536,23)
    draw(folder+('B' if gesture else 'A')+f'{index:02d}.jpg',x0,y0,952,536)
    panel(x0,y0,952,137,linear(0,y0,0,y0+137,[(ink,.45),(ink,0)]))
    slideTag(86,360,'相机录屏',sun)
    # Registration of the actual selector in the clockwise screen recording, after CCW rotation.
    xx,yy=(744,563) if gesture else (815,296+1.36*(195 if f<264 else float(np.interp((f-264)/6,range(18),[79,81,83,88,95,103,112,122,134,145,156,165,175,182,188,193,195,196]))))
    if not gesture and f<264:yy=296+1.36*195
    tr=1282 if gesture else 264
    size=48 if not gesture else 56
    circ(xx,yy,size,sun,1,4)
    burst(xx,yy,unit(f,tr,tr+37),sun,130)
    marker(516,564,34+89*prog,pale,.91)
    loc=G.c.getTotalMatrix().mapXY(xx,yy)
    xx=loc.x()*1080/G.w; yy=loc.y()*1080/G.w
    reset()
    panel(x0,y0,952,536,pale,.34,23,1.8)
    stripsheen(x0,y0,952,536,step(t,904 if gesture else 136,957 if gesture else 215),max(0,tilt))
    reset()
    if not gesture:
        tilt2=(1-step(t,145,231))-.81*step(t,310,367)
        card(x0,853,952,351,tilt2,-75)
        save();clip(x0,853,952,351,22)
        draw(folder+f'C{index:02d}.jpg',x0,853,952,351,src=(0,84,854,315))
        slideTag(86,917,'视频成片',ice)
        reset()
        panel(x0,853,952,351,pale,.3,22,1.8)
        reset()
        panel(66,1220,948,6,muted,.34,3)
        panel(66,1220,max(7,948*prog),6,ice,1,3)
    else:measure_lines(f,(z,prog))
    reset()
    if gesture:
        alpha=step(t,949,968)*(1-step(t,1044,1076))
        middle(540,1312,'转盘先到 9×，画面随后跟上',46,pale,a=alpha)
    else:
        alpha=step(t,194,219)*(1-step(t,332,355))
        middle(540,1312,'3× 先亮起，画面再平滑推近',46,pale,a=alpha)
    if not gesture and t>=355:
        u=unit(t,355,386)**2.4
        xx=mix(xx,540,u);yy=mix(yy,720,u)
        circ(xx,yy,49+890*u,sun,1,4+45*u)
        circ(xx,yy,945*u,sun)
    if gesture and t>=1052:
        f=mix(1422,1484,unit(t,1052,1094))
        from optics import tunnel_entry
        tunnel_entry(f)
def multiply(f):
    # Oversize phone glyphs become the actual focal ratio, then contract into a sample.
    bg(sun)
    header(f,'','点按变焦','0.5×    /    3×',True)
    v=fast(f,490,519)
    out=step(f,574,614)
    x=mix(540,146,out);y=mix(632,1007,out)
    if f<610:
        for j in range(3):
            r=460+j*73+24*beat(f)-out*270
            arc(x,y,r,130+f*.4+j*26,358+f*.4+j*26,ink,.26*(1-out),2)
        at(x,y,(.9+.18*(1-v))*(1-out*.98),-14*(1-v))
        if 513<=f<=574:
            for j in reversed(range(1,6)):
                dy=j*9*(1-step(f,536,574))
                middle(x+dy*.52,y+226-dy,'3×',693,ink,'s',.2,-31,2)
        middle(x,y+226,'3×',693,ink,'s',1,-31)
        reset()
    for i,(a,c) in enumerate([(493,'起步'),(511,'加速'),(535,'缓停')]):
        u=fast(f,a,a+22)
        x0=108+i*339
        if u:
            label(x0,1128+(1-u)*55,c,88,ink,'c',0,u*(1-out))
            if i<2:
                line(x0+211,1095,x0+286,1095,ink,u*(1-out),5)
                path([(x0+269,1078),(x0+286,1095),(x0+269,1112)],ink,u*(1-out),5)
    if f>=578:
        r=1790*unit(f,578,614)**2.35
        save();clipcircle(146,1007,r);graph(f);reset()
        circ(146,1007,19,sun)
def graph(f):
    dark(f,.58)
    header(f,'01','点按变焦','CURVE')
    label(66,186,'iPhone 14 Pro  ·  录屏估算',33,muted)
    finish=step(f,827,873)
    if f<864:
        ix=0 if f<691 else 1 if f<769 else 2
        at(116,312,1-.04*finish)
        letters(f,[595,685,764][ix],62,368,['轻轻起步','中间加速','平稳刹住'][ix],139,sun,'c',-3,1,13)
        reset()
    if f>=864:
        letters(f,858,64,357,'主体行程',104,pale,'c',0,1,19)
        label(1006,358,'≈ 335 ms',110,sun,'s',1,fast(f,856,887),-2)
    # Real clip and Swift series, aligned at 10% to compare shape only.
    l,r,top,base=144,987,510,1016
    width=r-l
    xt=lambda t:l+t/.7*width
    yt=lambda p:base-p*(base-top)
    ux,py=tap
    adj=ux-np.interp(.1,py,ux)+.0532
    elapsed=unit(f,627,812)**1.84*.7
    for i in [0,.1,.5,.9,1]:
        y=yt(i)
        line(l,y,r,y,pale,.19 if i in [0,1] else .10,2)
        label(l-19,y+10,f'{round(i*100)}%',27,sun if i in [.1,.9] else muted,'m',1)
    for j in range(8):
        x=xt(j/10)
        line(x,top,x,base,pale,.075,2)
        label(x,base+51,str(j*100),26,muted,'m',.5)
    label(r,base+102,'时间（毫秒）',26,muted,'c',1)
    label(l,top-43,'缩放进度',32,pale)
    # The graph follows the original optical-flow samples, including small real-world fluctuations.
    panel(xt(.0532),top,xt(.3882)-xt(.0532),base-top,sun,.094*finish)
    data=np.linspace(0,elapsed,160)
    yy=np.interp(data,adj,py)
    xy=np.stack([xt(data),yt(yy)],1)
    save();clip(l-5,top-19,width+10,base-top+30)
    path([(l,base),*xy,(xy[-1,0],base)],linear(l,top,l,base,[(sun,.22),(sun,.01)]))
    path(xy,sun,1,7)
    mask=(adj>=0)&(adj<elapsed)
    points(np.stack([xt(adj[mask]),yt(py[mask])],1),sun,.86,10)
    reset()
    x,y=xy[-1]
    if f<856:
        circ(x,y,15,sun);glow(x,y,70,sun,.63)
        label(r,466,str(min(100,round(yy[-1]*100)))+'%',69,sun,'s',1)
        line(x,y,x,base,sun,.52,2.4)
    if f>=826:
        u=step(f,826,864)
        for a,b in [(15.078,15.81),(15.845,16.56),(19.11,19.76),(19.817,20.46),(20.482,21.25),(22.117,22.83)]:
            tx,ty=profile(0,a,b)
            tx+=.0532-np.interp(.1,ty,tx)
            vals=np.interp(data,tx,ty)
            path(np.stack([xt(data),yt(vals)],1),sun,.3*u,2.1)
        for t,v in [(.0532,.1),(.3882,.9)]:
            line(xt(t),yt(v),xt(t),base,sun,u,2)
            circ(xt(t),yt(v),11,sun,u)
        y=826
        line(xt(.0532),y,xt(.3882),y,pale,u,3)
        for x in (xt(.0532),xt(.3882)):line(x,y-15,x,y+15,pale,u,4)
    if f>=895:
        u=fast(f,895,935)
        xx=np.arange(len(push))/60
        m=xx<.7*u
        if m.sum()>1:
            path(np.stack([xt(xx[m]),yt((push[m]-.5)/2.5)],1),ice,.91,4)
        label(1006,465,'澄影模拟   333 ms',39,ice,'c',1,u)
    s='10% 至 90%  ·  7 次推近的中位数' if f>=864 else '0.5×  →  3×     /     慢放观察'
    circ(87,1180,9,sun)
    label(119,1192,s,35,pale)
    if f>=960:
        u=unit(f,960,987)**2.4
        x=mix(xt(.3882),540,u);y=mix(yt(.9),720,u)
        w,h=22+1210*u,22+1560*unit(f,960,987)**1.75
        rr=11+38*sin(pi*u)
        save();clip(x-w/2,y-h/2,w,h,rr);tap_demo(f);reset()
        panel(x-w/2,y-h/2,w,h,sun,1,rr,4.5)

def shade():
    panel(0,0,1080,560,linear(0,0,0,560,[(ink,.91),(ink,.66),(ink,.52),(ink,0)],[0,.49,.64,1]))
    panel(0,850,1080,590,linear(0,850,0,1420,[(ink,0),(ink,.62),(ink,.92)]))
def tap_demo(f):
    z=read_tap(f)
    valley(f,z*1.69,540,621)
    shade()
    header(f,'01','点按模拟','60 Hz')
    label(66,225,'临界阻尼',91,pale)
    label(1010,222,'10% → 90%',44,pale,'s',1)
    for i,(name,dur) in enumerate([('推近',333),('拉远',283)]):
        active=(f<1116)==(i==0)
        x=68+i*477
        c=sun if active else pale
        alpha=1 if active else .58
        label(x,328,name,42,c,a=alpha)
        label(x+105,330,str(dur)+' ms',76,c,'s',a=alpha,ls=-1)
        line(x,361,x+dur*1.23,361,c,alpha,5)
    pill(f,.5 if f<1034 or f>=1116 else 3)
    middle(540,1198,'模拟画面  ·  '+zstring(z),35,pale)
    if G.frame>=876:
        v=step(G.frame,876,914)
        save();clipcircle(109+431*v,1065-345*v,51+935*v)
        evidence(f,True);reset()
def dial_demo(f):
    t=G.frame
    goal,zoom,actual=follow(t)
    valley(f,actual,540,603)
    shade()
    header(f,'02','转盘模拟','60 Hz')
    index=0 if t<1274 else 1 if t<1357 else 2
    letters(t,[1207,1268,1352][index],62,260,['慢滑微调','快扫拉近','反向折返'][index],114,pale,'c',-2,2,20)
    for k,(x,text_,v,c) in enumerate([(68,'目标',goal,pale),(397,'刻度',zoom,sun),(731,'画面',actual,ice)]):
        label(x,349,text_,34,c)
        label(x+85,352,'%.2f×'%v,49,c,'s')
    if index==2:
        burst(540,604,unit(t,1357,1381),pale,287)
    logwheel(f,zoom,1-step(f,1935,1976))
    e=step(f,1644,1677)*(1-step(f,1928,1956))
    middle(540,1155,'对数刻度   ·   跟随时间常数 26 ms',36,pale,a=e)
    if t>=1399:
        panel(0,0,1080,1440,ink,step(f,1935,1982))
        from dots import swarm
        swarm(mix(1935,1982,unit(t,1399,1440)))

