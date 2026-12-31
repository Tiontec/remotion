"""光的去向 · Lucida / Field Notes 02.  One continuous timeline in quarter notes."""
from footage import *
T0=1.33
N=3624
cues=[(float(a),float(b),s) for a,b,s in [l.split('\t') for l in Path('captions.tsv').read_text().splitlines()]]
def rgbmix(a,b,t):
    return '#'+''.join(f'{round(lerp(int(a[i:i+2],16),int(b[i:i+2],16),t)):02x}' for i in (1,3,5))
paper='#f8f6ee';blue='#113dbb';ultra='#103ac4';navy='#101e37';red='#fc4e28';sun='#ffcf38';snow='#fffffa'
def noise():
    rnd=np.random.default_rng(352)
    bg=np.ones((H,W,4),np.uint8)*255
    bg[:,:,:3]=np.clip(np.array([248,246,239])+rnd.normal(0,1.4,(H,W,1)),0,255)
    return bg
back=noise()
def sheet():
    d=Frame();d.buf[:]=back;return d
def shadow(d,x,y,w,h,r=0,rot=0,intensity=.17,blur=47):
    if intensity>.001:lib.shadow(d.p,x*S,(y+.32*blur)*S,w*S,h*S,r*S,rot,intensity,blur*S)
def fill(d,c,a):
    if a>.001:d.box(540,720,1090,1450,0,c,a)
def plus(d,x,y,s=12,c=blue,a=1):
    d.line(x-s,y,x+s,y,2,c,a);d.line(x,y-s,x,y+s,2,c,a)
def lineprint(d,x,y,s=13,c=blue,a=1):
    for i in range(12):
        g=pi*i/6
        d.line(x+cos(g)*s*.3,y+sin(g)*s*.3,x+cos(g)*s,y+sin(g)*s,max(2,s*.13),c,a)
def imprint(d,a=1,c=blue,name='FIELD NOTES',n='02'):
    if a<.001:return
    lineprint(d,82,68,21,c,a)
    d.txt('LUCIDA',126,68,27,c,'d',a,'left',space=1)
    d.txt('澄影相机',275,68,24,c,'b',a,'left',space=3)
    d.txt(name+'   /   '+n,1010,68,22,c,'m',a,'right',space=1)
    d.line(65,112,1015,112,2,c,a*.73)
def label(d,text,x,y,a=1,c=blue):
    d.dot(x+7,y,7,red,a);d.txt(text,x+30,y,24,c,'m',a,'left',space=1)
def printphoto(d,n,x,y,w,h,angle=0,a=1,z=1,bd=15,fx=.5,fy=.5):
    if a<=.001 or x-w*.85>1080 or x+w*.85<0 or y+h*.85<0 or y-h*.85>1440:return
    shadow(d,x,y,w+bd*2,h+bd*2,2,angle,.18*a,42)
    d.im('blank',x,y,w+bd*2,h+bd*2,1,a,angle)
    d.im(n,x,y,w,h,1,a,angle,z,fx,fy)
def cutin(d,s,x,y,sz,c,face,t,start,**kw):
    f=rise(t,start,start+1.8)
    d.txt(s,x,y+32*(1-f),sz,c,face,f,**kw)
def deck(d,t):
    # The opening photograph never cuts. Its print edges appear as we pull back.
    k=rise(t,-1.97,1.42)
    strip=rise(t,5.6,9.4)
    leave=rise(t,12.65,16.75)
    x=540-1240*leave;y=lerp(720,786,k)+12*strip
    w=lerp(1120,930,k);h=lerp(1494,912,k)
    z=1.03+.34*(1-rise(t,-3.8,3.3))+.035*rise(t,2,8)
    imprint(d,k*(1-strip),blue,'FIELD NOTES')
    if k>.01:
        k2=rise(t,-1,1.49)*(1-strip)
        d.txt('Lucida',60,213-90*(1-k2),218,blue,'i',k2,'left',stroke=1.3)
        d.txt('澄影',1008,219+47*(1-k2),129,blue,'s',k2,'right',space=6)
    if t<9.5:
        shadow(d,540,y,w,h,0,0,k*.14)
        d.im('P08@1500',540,y,w,h,z=z)
        # Sun/star and two concentric glass surfaces lock to the actual highlight.
        fx=540-w*.032*z;fy=y+h*.026*z*max(1,w/.75/h)
        r=seq(t,(-3.2,225),(-1,140),(1.92,95),(4.5,111),(7.1,460))
        a=1-rise(t,4.5,6.95)
        d.glass(fx,fy,2*r,2*r,r,t*.6,.99,a,.018)
        d.dot(fx,fy,r+12,white,.62*a,1.55)
        d.ticks(fx,fy,r+17,72,.16*t,a*.8,major=9,sz=.52)
        if k>.01:
            c=window(t,.7,7.45,1.4)
            d.im('fade',540,y+h*.285,w,h*.43,a=c,crop=(.5,.5,1,1))
            d.txt('光的去向',118,1109+42*(1-c),90,snow,'s',c,'left',space=9)
            d.txt('iOS    +    Android',121,1196,28,snow,'d',c,'left',space=1)
            d.txt('Nº 02',961,1161,46,snow,'i',c,'right')
            for xx in [50,1030]:
                for yy in [310,1261]:plus(d,xx,yy,10,blue,c)
    # Three offset prints fan across the original cover.
    if t>5.45:
        k=rise(t,5.45,9.42)
        fill(d,paper,k)
        a=k*(1-leave)
        imprint(d,a,blue,'ON LOCATION','01')
        d.txt('光，落在日常。',62,238+36*(1-k),86,blue,'s',a,'left')
        d.txt('Still life',1005,260,63,blue,'i',a,'right')
        slides=[('P06@830',-60,798,-.10,5.6),('P10@830',495,731,.052,6.6),('P04@830',1050,797,.115,7.66),('P09@1100',596,782,-.051,9.73)]
        for j,(n,X,Y,angle,start) in enumerate(slides):
            f=rise(t,start,start+3.12)
            if f<.001:continue
            k3=rise(t,9.9,13.3)
            w=566 if j!=3 else 619
            cx=X+[-570,1140,790,1130][j]*(1-f)-64*rise(t,7,13)-1170*rise(t,12.65+j*.13,16.9+j*.14)
            if j!=3:cx+=(-229 if j<2 else 34)*k3
            cy=Y+(1-f)*(135 if j%2 else -127)+12*sin(t*.59+j*2)
            printphoto(d,n,cx,cy,w,w*4/3,angle+(1-f)*.32+.009*sin(t*.7),z=1.013+.018*f,bd=15)
        if t>12.5:fill(d,paper,leave)
def device(d,x,y,w,p,a=1):
    h=w*13/6;r=w*.119
    if x-w*.6>1080 or x+w*.6<0:return
    shadow(d,x,y,w*1.05,h+.054*w,r+.027*w,0,.26*a,53)
    for factor,col in [(.033,'#29303d'),(.03,'#d6d8d7'),(.023,'#65696a'),(.020,'#060608')]:
        b=factor*w;d.box(x,y,w+2*b,h+2*b,r+b,col,a)
    d.im(p,x,y,w,h,r,a)
def magnification(d,t,x,y):
    # Mark taps from the recorded zoom rail. The screen itself runs at original speed.
    s=(t-24)*BEAT+.047
    state=0; vel=0
    for i,start in enumerate([.917,2.283,3.083,3.883,4.700,6.150]):
        delta=1 if not i%2 else -1
        length=.345 if delta>0 else .462
        v=lim((s-start)/length)
        state+=delta*e(v)
        vel+=delta*30*v*v*(1-v)**2
    a=window(t,23.22,40.12,1.55)*(1-window(t,30.5,32.5,.85))
    if not a:return
    z=.5*30**state
    label(d,'ZOOM',x-182,y-333,a)
    d.txt('非线性',x-187,y-203,100,blue,'s',a,'left')
    d.txt('变焦',x-185,y-79,103,blue,'s',a,'left')
    d.txt(('0.5' if z<.55 else ('15' if z>14.95 else f'{z:.1f}'))+'×',x-181,y+97,109,navy,'d',a,'left',fit=360)
    # Moving point on a logarithmic interpolation, no simulation over the actual UI.
    def curve(u):return x-171+333*u, y+371-164*e(u)
    u=0
    for j in range(46):
        l=j/46;r=(j+1)/46
        d.line(*curve(l),*curve(r),5,blue,a*(1 if l<state else .23))
    for i in range(13):
        l=x-171+i*333/12
        d.line(l,y+399,l,y+399+(18 if not i%3 else 9),2,blue,.7*a)
    d.dot(*curve(state),22,red,a*.18);d.dot(*curve(state),12,red,a)
@lru_cache(None)
def list_source():return Stream('pano')
def list_frame(s):return list_source().at(s)
def camera(d,t):
    arrive=rise(t,13.6,17.52)
    # First device enters between the two prints. The same glass edge survives until the lake.
    if t<17.52:deck(d,t)
    shift=rise(t,29.48,33.5)
    openup=rise(t,45.75,51.8)
    cobalt=rise(t,39.9,43.65)
    fill(d,ultra,cobalt)
    x=lerp(1470,734,arrive)-418*shift+224*openup
    y=693+17*sin(.3*t)*(1-openup)+27*openup
    w=483+27*rise(t,16.6,21.9)-20*rise(t,21.9,24.35)+38*sin(pi*shift)**2+26*rise(t,36.1,40)+670*openup
    if t<51.8:
        a=arrive*(1-cobalt)
        imprint(d,a,blue,'IN CAMERA','02')
        imprint(d,cobalt*(1-openup),snow,'PANORAMA','03')
        if t<24:
            al=window(t,15,23.8,1.66)
            xx=64+102*(1-arrive)
            label(d,'CONTROL',xx,375,al)
            d.txt('一触',xx-4,514,121,blue,'s',al,'left')
            d.txt('即开',xx-4,666,121,blue,'s',al,'left')
            d.txt('Tools',xx,819,88,blue,'i',al,'left')
            d.line(xx,925,xx+356,925,2,blue,al*.6)
            d.txt('液态玻璃面板',xx,992,41,navy,'b',al,'left',space=2)
        if 23<t<40.25:
            # Swap the editorial copy while hidden behind the passing device.
            magnification(d,t,253+551*shift,660)
        if 39.1<t<50:
            a=window(t,40.22,49.25,2.1)
            col=rgbmix(blue,snow,rise(t,40.34,41.57))
            xx=652+150*openup
            d.txt('360°',xx,479+39*(1-a),154,col,'d',a,'left',fit=380)
            d.txt('全景',xx,644,132,col,'s',a,'left')
            d.txt('Panorama',xx,785,77,snow,'i',a,'left',fit=382)
            d.line(xx,892,xx+350,892,2,snow,a*.8)
            d.txt('拖动环视',xx,966,47,snow,'b',a,'left',space=4)
    h=w*13/6;r=.119*w
    if t<23.93:
        # Let the open menu breathe. Preserve the original opening and closing movements.
        s=seq(t,(15.9,0),(17.65,.78),(21,1.12),(23.2,1.92))
        p=clip('tools',s)
    elif t<39.9:p=clip('zoom',.047+(t-24)*BEAT)
    elif t<44.71:p=clip('tools',seq(t,(40,2.64),(42,3.85),(44.71,4)))
    elif t<49.05:p=list_frame(min(2.70,1.64+(t-44.71)*BEAT))
    else:p=clip('pano',3.41+max(0,t-48)*.362)
    if t<51.8:
        device(d,x,y,w,p)
        if 23.4<t<23.93:d.im(clip('zoom',0),x,y,w,h,r,rise(t,23.4,23.93))
        if 39.3<t<39.9:d.im(clip('tools',2.64),x,y,w,h,r,rise(t,39.3,39.9))
        if 41<t<44.71:
            b=rise(t,42.9,44.71)
            X=x+.312*w*(1-b);Y=y-.085*h*(1-b)
            rr=.093*w
            m=rise(t,41.5,42.71)
            d.glass(X,Y,rr*2,rr*2,rr,t,.5,m*(1-b),.02)
            d.dot(X,Y,rr+8,sun,m*(1-b),3)
            if b>.001:
                d.im(list_frame(1.64),X,Y,lerp(2*rr,w,b),lerp(2*rr,h,b),lerp(rr,r,b),rise(b,0,.38))
    if 46.18<t<49.05 or t>=51.8:
        b=rise(t,46.18,49.05)
        X=x-.236*w*(1-b);Y=y-.04*h*(1-b)
        ww=w*(.44+.56*b);hh=h*(.107+.893*b)
        view=clip('pano',3.41+max(0,t-48)*.362)
        d.im(view,X,Y,ww,hh,lerp(.045*w,r,b),rise(b,.0,.22))
        if b<1:d.box(X,Y,ww,hh,lerp(.045*w,r,b),snow,sin(pi*b)*.99,3)
    if t>48:
        al=rise(t,49.6,52.6)
        d.shade(.64*al,0,.64*al,navy)
        if al:
            a=al*(1-rise(t,61.1,63.4))
            d.txt('360°',67,152,155,snow,'d',a,'left')
            d.txt('环视全景',1010,175,53,snow,'s',a,'right',space=4)
            d.line(71,270,1009,270,2,snow,a*.8)
            d.txt('P A N O R A M A',70,322,24,snow,'m',a,'left')
            # The compass moves with the actual sweep through the landscape.
            k=rise(t,50.6,64)
            for i in range(-22,50):
                X=540+i*37-718*k
                if 68<X<1012:
                    f=min(1,(X-68)/46,(1012-X)/46)
                    d.line(X,1141,X,1141+(36 if i%4==0 else 17),2.8,snow,a*f)
            d.dot(540,1110,8,sun,a)
            d.line(540,1133,540,1197,4,sun,a)
def caption(d,t):
    for i,(start,end,words) in enumerate(cues):
        a=window(t,start,end,.86)
        if a<=.003:continue
        b=rise(t,40.45,41.49)*(1-rise(t,90.14,90.55))
        if 87.7<t<90.63:d.im("fade",540,1290,1080,300,a=window(t,87.7,90.63,.77)*.92,crop=(.5,.5,1,1))
        if t>110:b=0
        if 46<t<54:d.im('fade',540,1290,1080,300,a=window(t,46,54,2)*.9,crop=(.5,.5,1,1))
        c=rgbmix(navy,snow,b)
        # Subtitles are independent of the glass pass.
        d.txt(words,540,1349+(1-a)*16,40,c,'b',a,space=1.4,fit=956)
def draw(t,subtitles=True):
    d=sheet()
    if t<13.6:deck(d,t)
    elif t<62.15:camera(d,t)
    else:second(d,t)
    if subtitles:caption(d,t)
    return d

def transport(d,t):
    # A double rail carries both moving photographs through a common film gate.
    bg=rise(t,71.9,76.7)
    fill(d,rgbmix(ultra,'#091326',bg),1)
    shift=rise(t,72.5,76.5)
    imprint(d,1,snow,'MOVING PICTURES','04')
    x=540-1064*shift;y=778
    for side in [-1,1]:
        xx=540+side*386
        d.line(xx,295,xx,1261,1.6,snow,.48)
        for i in range(22):
            yy=304+i*45
            d.box(xx+side*25,yy,18,11,2,snow,.67)
    if shift<1:
        h=905+35*rise(t,63.5,73.5);w=h*.75
        title=window(t,62,74.74,1.3)
        d.txt('一起入镜',x-475,218,97,snow,'s',title,'left',space=4)
        d.txt('双摄 · 双片门全开',x+470,235,43,snow,'b',title,'right',space=1.4)
        d.txt('Both sides',x-462,785,58,snow,'i',title,rot=-pi/2)
        d.txt('01    /    02',x+462,773,24,snow,'m',title,rot=pi/2)
        v=clip('dual',(t-64.65)*BEAT)
        printphoto(d,v,x,y,w,h,bd=10)
        a=window(t,66.5,72.5,1.52)
        # Cut a subtle glass rim around the existing front-camera inset.
        f=.319*w
        d.glass(x-.30*w,y-.311*h,f,f*1.334,34,.46*t,.38,a,.02)
        d.box(x-.30*w,y-.311*h,f+9,f*1.334+8,39,sun,a*.95,3)
    if shift>0:
        X=x+1064
        b=rise(t,76.4,79.8)
        w=705+b*432;h=w*4/3;Y=lerp(y,720,b)
        # Keep the key photo until the live movement starts.
        s=max(.251,min(2.18,(t-77.55)*.325))
        p=clip('live',s)
        printphoto(d,p,X,Y,w,h,bd=10)
        if t<78.6:
            a=1-rise(t,76.4,78.6)
            d.txt('实况照片',X-475,219,97,snow,'s',a,'left',space=4)
            d.txt('Live Photo',X+470,226,83,snow,'i',a,'right')
        a=rise(t,77.65,80.23)
        if a:
            d.shade(.46*a,0,.77*a,navy)
            ax=119;ay=133
            d.dot(ax,ay,19,sun,a)
            for i in range(2):d.dot(ax,ay,31+i*11,sun,a,3)
            d.txt('实况',189,ay,44,sun,'b',a,'left',space=4)
            d.txt('Live Photo',1004,ay,61,snow,'i',a,'right')
            q=seq(t,(78,0),(80.24,1),(81.5,0))
            if q:
                r=122+60*q
                d.glass(543,703,2*r,2*r,r,t,.8,q,.02)
                d.dot(543,703,r+11,snow,q*.7,1.4)
            for i in range(53):
                xx=88+904*i/52
                lh=39 if not i%13 else 16
                d.line(xx,1193-lh*.5,xx,1193+lh*.5,3,snow,a*.76)
            xx=88+904*s/2.2
            d.line(xx,1150,xx,1236,5,sun,a)
            d.txt(f'{s:04.2f} s',993,1102,30,snow,'m',a,'right')
            a1=window(t,81.3,87.25,1.36)
            d.txt('让这一秒',70,310+(1-a1)*31,90,snow,'s',a1,'left',space=2)
            d.txt('动起来。',68,429+(1-a1)*31,90,snow,'s',a1,'left',space=2)

def iris(d,other,x,y,phase):
    r=lerp(-12,1290,phase)
    lib.wipe(d.p,other.p,x*S,y*S,r*S,16*S,0,0)
    if 0<r<1220:
        d.dot(x,y,r+2,snow,.81,4)
        d.dot(x,y,r+17,snow,.5,1.8)
def spread(d,t):
    # Pass from a point of night light to the sun above the glass canopy.
    k=rise(t,87.92,91.17);zoom=rise(t,91.75,94.46)
    x=540-638*zoom
    y=712-42*k
    w=lerp(1080,948,k);h=lerp(1450,824,k)
    imprint(d,k*(1-zoom),blue,'DAYLIGHT','05')
    shadow(d,x,y,w,h,0,0,.14*k)
    d.im('P11@1700',x,y,w,h,z=1.02+.18*(1-k))
    a=window(t,87.4,92.96,1.4)
    if a:
        r=seq(t,(87,74),(89.2,190),(92.5,76))
        d.glass(x,y+42,2*r,2*r,r,t,.8,a,.01)
        d.dot(x,y+42,r+8,snow,.63*a,2)
        d.ticks(x,y+42,r+20,60,-t*.05,a*.8,major=5,sz=.52)
    if k:
        k=rise(t,90.7,91.85)
        d.txt('光的另一面',x-473,1187,91,blue,'s',k*(1-zoom),'left',space=4)
        d.txt('Daylight',x+470,1190,76,blue,'i',k*(1-zoom),'right')
    if zoom:fill(d,paper,zoom)
def gallery(d,t):
    if t<94.46:spread(d,t)
    k=rise(t,90.8,95.26)
    x=lerp(1510,739,k)
    q=rise(t,100.4,104.4)
    w=461+46*rise(t,94,100)-41*q
    y=694+13*cos(.49*t)
    leave=rise(t,110.99,115.75)
    x-=199*q
    a=1-leave
    imprint(d,k*a,blue,'PHOTO LIBRARY','06')
    a1=window(t,92.6,102.5,1.8)
    if a1:
        d.txt('回到',68-151*q,455,123,blue,'s',a1,'left')
        d.txt('那一天',68-151*q,599,115,blue,'s',a1,'left')
        d.txt('Library',71-151*q,769,94,blue,'i',a1,'left')
        label(d,'GALLERY',73-151*q,936,a1)
        d.txt('双指缩放图库',72-151*q,1022,39,navy,'b',a1,'left',space=2)
    if t<104:s=1.1+(t-92)*.534
    else:s=7.508+(t-104)*.431
    if q>0:
        at=q*(1-leave)
        d.txt('日',140,503,124,blue,'s',at)
        d.txt('期',140,673,124,blue,'s',at)
        d.txt('索',140,843,124,blue,'s',at)
        d.txt('引',140,1013,124,blue,'s',at)
        d.line(893,397,893,999,3,blue,.29*at)
        p=seq(s,(7.55,2),(7.95,1),(8.39,1),(8.71,0),(9.50,0),(9.82,1),(10.4,1),(10.73,2))
        for i,tag in enumerate(['年','月','全部']):
            c=rgbmix('#657488',blue,1-min(abs(i-p),1))
            d.txt(tag,951,397+i*301,44,c,'b',at)
        d.dot(893,397+301*p,14,red,at)
    p=clip('roll',min(11.55,s))
    device(d,x,y-1350*leave,w*(1-.42*leave),p)
    if t>111:fill(d,paper,leave)
def second(d,t):
    if t<65.65:
        camera(d,t)
        b=Frame()
        transport(b,t)
        iris(d,b,545,442,rise(t,62.15,65.65))
    elif t<86:transport(d,t)
    elif t<90.15:
        transport(d,t)
        b=sheet();spread(b,t)
        iris(d,b,542,745,rise(t,86,90.15))
    elif t<90.8:spread(d,t)
    elif t<111.1:gallery(d,t)
    else:ending(d,t)
def ending(d,t):
    if t<115.75:gallery(d,t)
    # Three prints rise out of the library and reveal the two physical screens.
    submit=rise(t,116.85,120.86)
    end=rise(t,125.93,129.12)
    if t<119.88:
        a=window(t,113.37,118.68,1.48)
        imprint(d,a,blue,'SELECTED STILLS','07')
        d.txt('再看一眼。',62,234+40*(1-a),100,blue,'s',a,'left')
        d.txt('Encore',1010,244,82,blue,'i',a,'right')
    if t<121.4:
        shots=[('tree@833',65,775,-.12,-1170),('P08@820',953,767,.147,1170),('road@960',543,796,-.029,-59)]
        for i,(n,x,y,angle,travel) in enumerate(shots):
            s=rise(t,111.1+.76*i,114.9+.79*i)
            if s<.001:continue
            f=rise(t,116.8+i*.29,120.27+i*.29)
            w=561+73*(i==2)
            xx=x+travel*(f+.27*(1-s))+(.5-i)*12*sin(t*.9)
            yy=y+1240*(1-s)-f*(268 if i!=2 else 1440)
            printphoto(d,n,xx,yy,w,w*4/3,angle+.32*(1-s)+.16*f,z=1.025+.02*sin(t*.46))
    if t>117.4:
        fill(d,paper,rise(t,117.4,121.32))
    if t>117.45:
        k=rise(t,118.41,121.63)
        a=k*(1-rise(t,125.64,127.85))
        d.txt('澄影',71,143+(1-k)*36,113,blue,'s',a,'left',space=6)
        d.txt('Lucida',1014,133,146,blue,'i',a,'right')
        for j in range(2):
            side=j*2-1
            entry=rise(t,117.5+.48*j,121.63+.4*j)
            ex=rise(t,125.35+(.18*j),129.34)
            if entry<.001 or ex> .999:continue
            x=540+side*(230+563*(1-entry)+649*ex)
            y=728+352*(1-entry)+side*9*sin(t*.64)-95*ex
            w=376+33*rise(t,121,126)-70*ex
            n='phone_android' if j else 'phone_ios'
            device(d,x,y,w,pic(n+'@665'))
            d.txt('Android' if j else 'iOS',x,y+w*13/12+72,41,navy,'d',a,space=1)
    if t>125.4:
        # The blue dot printed on the masthead opens into the app icon.
        g=rise(t,125.43,129.89)
        b=rise(t,127.13,129.61)
        imprint(d,b,blue,'OPEN SOURCE','08')
        if g>.001:
            w=255*g+9*sin(pi*g)
            y=680-296*g-7*rise(t,130,135.5)
            shadow(d,540,y,w,w,.225*w,0,.22*g,52)
            d.im('icon',540,y,w,w,.225*w,g)
        d.txt('澄影相机',540,642+83*(1-b),135,blue,'s',b,space=6,fit=914)
        c=rise(t,126.95,129.88)
        d.txt('Lucida',540,816+36*(1-c),133,blue,'i',c)
        m=rise(t,127,129.85)
        d.line(540-345*m,959,540+345*m,959,2,blue,m*.68)
        d.dot(540,959,11,red,m)
        d.txt('iOS   /   Android',540,1044+35*(1-m),39,navy,'d',m,space=1)
        d.txt('雾峥奕 开发   ·   双端开源',540,1135+36*(1-m),42,navy,'b',m,space=2)
        d.txt('github.com/Tiontec',540,1233+42*(1-m),48,blue,'d',m,space=.9)
        d.txt('官网',365,1320+42*(1-m),40,navy,'b',m,space=2)
        d.txt('tsp.furryhk.cn',600,1320+42*(1-m),48,blue,'d',m,space=.9)
        if b>0:
            for x in (76,1004):plus(d,x,1350,13,blue,b)
