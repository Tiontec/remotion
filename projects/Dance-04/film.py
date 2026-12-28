"""Edit scenes on the musical grid. One beat = 10 / 23 seconds."""
from studio import *
cues=[(float(a),float(b),s) for a,b,s in (line.split('\t') for line in Path('captions.tsv').read_text().splitlines())]
def caption(d,t):
    for a,b,txt in cues:
        if a<=t<b:
            k=window(t,a,b,.52)
            if a==8:k*=window(t,9.1,15.19,.63)
            d.shade(0,0,.73*k,'#030506')
            d.txt(txt,540,1328+17*(1-k),40,white,'b',k,fit=970)
            return
def kicker(d,t,t0,s,x=72,y=107,fade=1):
    a=rise(t,t0,t0+1.1)*fade
    d.dot(x+7,y,7,gold,a)
    d.txt(s,x+31,y,24,gold,'m',a,'left',space=2)
def header(d,t,at,s,title,fade=1,sz=102,y=232):
    kicker(d,t,at-.38,s,fade=fade)
    for i,c in enumerate(title):
        a=ease((t-at-.105*i)/1.36)
        d.txt(c,72+sz*(i+.49),y+78*(1-a),sz,white,'b',a*fade,scale=.89+.11*a,stroke=.8)
def sub(d,s,x,y,a=1):
    d.txt(s,x,y,29,cream,'r',a,'left',space=1)
def badge(d,s,x,y,w,light=white,a=1):
    d.box(x,y,w,57,29,'#06080c',.63*a)
    d.box(x,y,w,57,29,white,.42*a,1.6)
    d.txt(s,x,y,25,light,'b',a)
def backdrop(d,n,t,top=.76,mid=.48,bot=.85):
    d.im('blur_'+n,z=1.14+.08*sin(t*.125),fx=.3+.2*cos(t*.095))
    d.shade(top,mid,bot)
def pulse(t,beat,d=1):
    if t<=beat or t>=beat+d:return 0
    return sin(pi*(t-beat)/d)**2
def orbit(d,x,y,r,t,a=1):
    d.dot(x,y,r,white,a*.57,1.7)
    d.ticks(x,y,r+10,120,t*.055,a*.79,major=10,sz=.78)
    q=-.86+.24*t
    d.dot(x+r*cos(q),y+r*sin(q),9,gold,a)
    d.dot(x+r*cos(q),y+r*sin(q),18,white,.56*a,1.5)
def intro(d,t):
    pull=rise(t,6.7,11.4);push=rise(t,13.53,16.3)
    a=1-rise(t,6.35,8.05);b=window(t,9.35,14.74,1.52)
    backdrop(d,'road',t,.85,.41,.78)
    # Start inside the tree photo. Move the same image into the Android finder.
    w=lerp(1130,413,pull);x=lerp(540,295,pull)-710*push
    y=lerp(720+204*w/1179,727,pull)
    d.phone(x,y,w,False,1)
    if pull<1:
        d.im('tree@1430',x,lerp(720,y-209*w/1179,pull),w,lerp(w*4/3,w*1422/1179,pull),0,1-rise(t,10.05,11.4),z=1+(1-pull)*(.28*(1-rise(t,-1,3.9))+.014*t))
    w2=lerp(415,1275,push)
    d.phone(lerp(1450,788,rise(t,7.45,11.21))-248*push,lerp(727,720+242*w2/1179,push),w2,True)
    if a>0:
        d.shade(.73*a,.02*a,.65*a)
        r=seq(t,(-1,101),(2,262),(6,321),(8.1,512));cy=625-7*cos(t)
        d.glass(540,cy,2*r,2*r,r,t*.34-1,.79,a,.01)
        orbit(d,540,cy,r+11,t,a)
        for i,c in enumerate('澄影'):
            k=ease((t+.03-.22*i)/1.9)
            d.txt(c,540+(i-.5)*(212+48*(1-k)),185+35*(1-k),206,white,'b',a*(.74+.26*k),scale=.7+.3*k,stroke=2)
        d.txt('L U C I D A',540,1074,67,white,'d',a*rise(t,.3,2.2),space=9,stroke=.85)
        d.txt('iOS    /    Android',540,1156,31,gold,'m',a*rise(t,1.1,2.9))
    if b>0:
        d.txt('澄影相机',540,137+32*(1-b),96,white,'b',b,space=4)
        for X,v in [(295,'Android'),(788,'iOS')]:d.txt(v,X,1242,37,white,'d',b,space=1)
def zoom_motion():
    # Closed form from the app for taps. Dial and camera each have their own time constants.
    z=v=0.;z=1.;dial=1.;arr=[];h=1/240
    for i in range(21*240):
        t=14+i*h/BEAT;drag=t>=23
        if drag:
            target=exp(seq(t,(23,log(3)),(26.25,log(1.14)),(28.8,log(2.18)),(31.1,0)))
            dial=target*exp(log(dial/target)*exp(-h/.026))
            a,b=(7.3,48) if dial>z else (11,35)
        else:
            target=1 if t<19 else 3;dial=target;a=b=10 if target>z else 12
        gap=dial-z
        if abs(gap)>1e-7:
            v=gap*max(0,min(b,v/gap))
            if a==b:
                slope=a*gap-v;res=(gap+slope*h)*exp(-a*h);v=(v+a*slope*h)*exp(-a*h)
            else:
                slow=(b*gap-v)/(b-a);fast=gap-slow
                res=slow+fast*exp(-(b-a)*h);v=(a*slow+b*fast*exp(-(b-a)*h))*exp(-a*h)
                res*=exp(-a*h)
            z=dial-res
        arr.append((z,dial if drag else z))
    return arr
motion=zoom_motion()
def zoom(d,t):
    z,dial=motion[max(0,min(len(motion)-1,round((t-14)*BEAT*240)))]
    end=rise(t,30.35,33);a=window(t,15.62,32.65,1)
    push=z+.18*(1-rise(t,16,18.65))
    d.im('road@1520',z=push,fx=.5,fy=.50)
    if z>1.25:d.im('road',z=push,fx=.5,fy=.50,a=rise(z,1.25,2.25))
    d.shade(.99*rise(t,15.4,16.5),.03,.79*a)
    header(d,t,16,'01    /    ZOOM','非线性丝滑变焦',a,100)
    k=rise(t,23.25,24.4)
    sub(d,'点按变焦   /   临界阻尼',77,354,a*(1-k))
    sub(d,'滑动变焦   /   对数刻度',77,354,a*k)
    d.txt("取景示意",1008,108,26,white,"r",a,"right")
    if a>0:
        # Real world target, animated zoom ratio & angular log ticks, no UI mockup
        X,Y=540,717
        r=100+31*sin(t*1.4)+20*pulse(t,19)
        for dx in (-1,1):
            for dy in (-1,1):
                px=X+dx*r;py=Y+dy*r*.75
                d.line(px,py,px-dx*29,py,3.7,gold,a*.94);d.line(px,py,px,py-dy*29,3.7,gold,a*.94)
        cy=1768+250*(1-a);R=650
        d.dot(540,cy,R+7,ink,.66*a)
        d.dot(540,cy,R+6,white,.6*a,2)
        for j in range(-12,42):
            q=(j/12-log2(dial))*.51
            if abs(q)>.94:continue
            k1=1 if not j%12 else .7 if not j%3 else .34
            x,y=540+R*sin(q),cy-R*cos(q)
            d.line(x,y,x-46*k1*sin(q),y+46*k1*cos(q),3 if k1>.5 else 2,white,.97*a)
        for f in [.5,1,2,3,4,5,8,10]:
            q=log2(f/dial)*.51
            if abs(q)>.92:continue
            d.txt(str(f),540+(R-83)*sin(q),cy-(R-83)*cos(q),34,gold if abs(q)<.03 else white,'d',a,rot=q)
        d.line(540,cy-R-21,540,cy-R+48,6,gold,a)
        d.glass(540,1003,228,108,54,.5*t,1,a,.47);d.txt(f'{z:.1f}×',540,1003,61,gold,'d',a,stroke=1)
    if end>0:
        d.dot(540,720,125+350*(1-end),gold,.9*end,4)
def pano(d,t):
    a=1-rise(t,37,41);k=rise(t,37.15,42.5);end=rise(t,53.2,56.7)
    backdrop(d,'lake',t,.91,.69,.95)
    if k<1:
        d.im('road@1660',z=1.01+.62*rise(t,31,36.8),fx=rise(t,32,37),fy=.5,a=1-k)
        d.shade(.98*(1-k),0,.82*(1-k))
    header(d,t,32,'02    /    PANORAMA','全景',(1-end)*(1-.78*pulse(t,37.8,4.6)),99)
    # Type follows the orbit around the horizon.
    k2=rise(t,32.5,33.9)*(1-end)
    d.txt('360°',309,234,128,gold,'d',k2*(1-.78*pulse(t,37.8,4.6)),'left',stroke=2)
    d.txt('原理示意',1008,108,26,white,'r',1-end,'right')
    if a>0:
        xx=540+seq(t,(31.6,-415),(34,0),(34.65,0),(35.3,275),(36.65,0),(37.6,0),(39,-224))
        for X in [xx-400,xx,xx+400]:
            d.dot(X,729,18,gold,a);d.dot(X,729,30,ink,.55*a,2)
        d.dot(540,729,112-34*pulse(t,34,1)-34*pulse(t,36.65,1),white,a,5)
        d.dot(540,729,139,gold,a*.78,2)
        for i,tt in enumerate([31.9,34,36.66]):
            p=rise(t,tt,tt+.72)
            d.im('road@520',274+i*266,1064+60*(1-p),241,180,16,p*a,z=1.88,fx=i/2)
            d.box(274+i*266,1064+60*(1-p),241,180,16,gold,p*a,3)
    if k>0:
        R=lerp(443,364,k)+20*sin((t-42)*.43)+end*415
        yy=753+16*cos(t*.52)
        yaw=-.94+.125*(t-38)+.95*rise(t,47,51)
        orbit(d,540,yy,R+28,t,.65*k*(1-end))
        d.sphere('lake',540,yy,R,yaw,.32*sin(.54*(t-38)),seq(t,(37,-1.9),(41,.2),(46.7,9)),1-rise(t,45,48),k)
        g=window(t,41,47.8,1.04)
        d.txt('本机拼接',540,1221,41,white,'b',g)
        g=window(t,47.7,55.3,.96)
        d.glass(540,1169,490,105,53,t*.3,1,g,.43)
        d.txt('.sphere',540,1168,61,white,'m',g)
        d.txt('iOS    /    Android',1008,244,30,white,'m',g,'right')
def dual(d,t):
    # Separate 4:3 gates converge on a shared 3:4 frame.
    backdrop(d,'window',t,.88,.55,.95)
    k=rise(t,55.1,59.1);m=rise(t,62.0,65.1);out=rise(t,69.4,72.85)
    w=lerp(1110,554,k)+35*m+500*out
    h=w*.75;gap=lerp(35,0,m)
    H0=746-14*m+out*260
    shift=(1-k)*350+(1-m)*116
    p=window(t,57.45,70.4,1.1)
    header(d,t,56,'03    /    DUAL OPEN GATE','双摄片门全开',p,94,203)
    d.txt('构图示意',1008,108,26,white,'r',p,'right')
    for i,(n,name) in enumerate([('lake','后置'),('window','前置')]):
        g=k if i==0 else rise(t,55.6,59.9)
        x=540+(2*i-1)*shift
        y=H0+(2*i-1)*(h+gap)/2
        r=lerp(50,0,m)
        d.im(n+'@934',x,y,w,h,r,z=1.07+.09*sin(.49*(t-56)+i),fy=.57 if not i else .34)
        d.box(x,y,w,h,r,white,.52*(1-m),2)
        badge(d,name,x-w*.5+82,y-h*.5+56,110,white,p*(1-out))
        s=1 if not i else -1
        x1=x+s*(w/2+40)
        d.line(x1,y-h*.5+2,x1,y+h*.5-2,1.7,white,g*(1-m)*.7)
        for l in [1,-1]:d.line(x1-10,y+l*h*.5,x1+10,y+l*h*.5,2,white,g*(1-m))
        d.txt('4:3',x1+s*92,y,68,gold,'d',g*(1-m),stroke=1)
    d.box(540,H0,w,h*2,1,white,.86*m*(1-out),2)
    if m>0:
        d.line(540-w/2,H0,540+w/2,H0,3,white,m)
        d.glass(540,H0,236,110,55,t*.59,1,m*(1-out),.49)
        d.txt('3:4',540,H0,65,gold,'d',m*(1-out),stroke=1.4)
    d.txt('双摄规格依机型而定',540,1248,26,gray,'r',p*(1-out),space=1)
def pro(d,t):
    y=rise(t,71.75,74.72);out=rise(t,78.2,80.84)
    a=window(t,71.7,80.35,.95)
    d.im('night',z=1.27-.16*y+.08*out,fx=.65-.34*y,fy=.38)
    d.shade(.67,.12+.29*(1-y),.76)
    header(d,t,72,'04    /    PRO','专业模式',a,104)
    d.txt('参数示意',1008,108,26,white,'r',a,'right')
    # Golden exposure needle follows a scroll of real photographic stop values.
    k=rise(t,73.95,76.6)
    cy=1017+209*(1-a)
    d.glass(540,cy,916,280,52,t*.4,.88,a,.52)
    for i,v in enumerate(['1/250','1/125','1/60','1/30','1/15','1/8','1/4']):
        x=540+(i-1-2*k)*200
        g=a*lim((400-abs(x-540))/116)
        d.txt(v,x,cy+60,47,gold if abs(x-540)<70 else white,'d',g,stroke=.5)
        for j in range(10):
            X=x+j*20
            d.line(X,cy-44,X,cy-(94 if not j else 68),2.4,white,a*lim((420-abs(X-540))/45)*(.81 if not j else .52))
    d.line(540,cy-94,540,cy+6,6,gold,a)
    d.txt('ISO',78,403,40,gold,'m',a,'left')
    d.txt(str(round((200+600*rise(t,73.1,76.46))/10)*10),188,394,97,white,'d',a,'left')
def grade(d,t):
    u=rise(t,79.8,82.35);v=rise(t,82.05,85.4);p=rise(t,85.32,88.4)
    z=1.12+.065*cos((t-80)*.7)
    d.im('road@1430',z=z)
    # Vertical reveals share identical source coordinates, preserving the horizon.
    for i,(n,s,x,w) in enumerate([('blue','冷调',0,355*u*(1-p)),('amber','暖调',1080-355*v*(1-p),355*v*(1-p))]):
        if w>1:
            d.im(n,x+w/2,720,w,1440,crop=(.5+((x+w*.5)/1080-.5)/z,.5,w/1080/z,1/z))
    d.shade(.93,.025,.76)
    a=window(t,79.65,88.55,1)
    header(d,t,80,'05    /    COLOR','调色盘',a)
    for i,(x,w) in enumerate([(355*u*(1-p),u*(1-p)),(1080-355*v*(1-p),v*(1-p))]):
        d.line(x,399,x,1134,2.8,white,w*.86)
        yc=(550 if i==0 else 890)+80*sin(t*.83+i)
        d.glass(x,yc,76,112,38,t,.8,w,.11)
        for dx in (-5,5):d.line(x+dx,yc-16,x+dx,yc+16,2.7,white,w)
    for i,s in enumerate(['冷调','原色','暖调']):
        d.txt(s,180+i*360,1101,43,white,'b',a*[u,1,v][i]*(1-p),space=6)
    for i,col in enumerate(['#5e92e9','#a2b5dc','#f0e3ce','#ffc475','#ff9052']):
        kk=rise(t,80.3+i*.15,81.7+i*.15)*(1-p)
        d.dot(839+i*36,226,16*kk,col,a)
def live(d,t):
    a=window(t,88.53,94.83,1.23);k=rise(t,87.1,89.66);m=rise(t,94.52,96.84)
    backdrop(d,'steps',t,.87,.56,.88)
    x=540;y=720+28*k
    w=lerp(1180,566,k)+m*673;h=w*4/3
    u=rise(t,90.2,94.6)
    for s in [-1,1]:
        xx=x+s*(w-156-44*u)
        d.im('steps@680',xx,y,340,654,30,k*.58,z=1.24+.12*sin(t*.6+s),fx=.5+s*.3)
    d.im('steps@930',x,y,w,h,35*k*(1-m),z=1.12+.23*u,fy=.32+.28*u)
    d.box(x,y,w,h,35*k*(1-m),white,.52*k,2)
    d.shade(.84*(1-k),0,.66*(1-k))
    header(d,t,88,'06    /    LIVE PHOTO','实况照片',a,99)
    d.txt('静帧示意',1008,108,26,white,'r',a,'right')
    for r,l in [(38,5),(54,3),(75,1.7)]:d.dot(917,230,r+14*pulse(t,90.25+r*.019,1.75),gold,a,l)
    d.dot(917,230,20,gold,a)
    for j in range(65):
        X=180+11.25*j;Y=1199
        d.line(X,Y-6,X,Y+(30 if j%8==0 else 12),2.2,gold if j<64*u else white,a*(1-m)*.82)
    d.dot(180+720*u,1204,11,gold,a*(1-m))
def optic(d,t):
    # Pre-drop: catch a real reflected ray, then dive into the lens.
    k=rise(t,95,97.95);f=rise(t,101.2,104.92)
    r=lerp(457,313,k)+670*f
    d.im('window',z=1.25+.14*sin((t-96)*.7),fy=.43)
    d.shade(.83,.29+.36*k,.85)
    x=540+86*sin(.54*(t-96))*(1-f);y=663+36*cos(t*.61)
    d.im('window',x,y,2*r,2*r,r,z=1.36-.2*f,fy=.36)
    d.glass(x,y,2*r,2*r,r,t*.53,1.4,1,.01)
    orbit(d,x,y,r+26,t,k*(1-f))
    a=window(t,96.49,102.87,1.45)
    d.txt('液态玻璃',540,181+(1-a)*44,115,white,'b',a,space=10)
    d.txt('L I Q U I D    G L A S S',540,1156,29,gold,'m',a,space=2)
def library(d,t):
    # Persistent photo identity through the Year → Month → All animation.
    backdrop(d,'road',t,.89,.67,.94)
    p=rise(t,103.25,106.8);m=rise(t,106.7,109.18);n=rise(t,109.1,111.85)
    u=rise(t,112,115.25);v=rise(t,115.1,117.66);end=rise(t,118.02,120.92)
    a=window(t,104.1,119.35,1.15)
    header(d,t,104,'07    /    LIBRARY','澄影相册',a,96,204)
    d.txt('交互示意',1008,108,26,white,'r',a,'right')
    # Top left tile is the same photograph through every layout.
    for j in [5,4,3,2,1,0]:
        col=j%3;row=j//3
        X=lerp(540 if j==0 else 1500,317+446*(j%2),m)
        Y=lerp(693 if j==0 else 1500,690+714*(j//2),m)
        X=lerp(X,221+319*col,n);Y=lerp(Y,485+384*row,n)
        w=lerp(lerp(890,426,m),302,n);h=lerp(lerp(742,715,m),367,n)
        if j==0:
            w=lerp(1190,w,p);h=lerp(1560,h,p);Y=lerp(720,Y,p)
            X=lerp(X,540,end);Y=lerp(Y,720,end);w=lerp(w,1080,end);h=lerp(h,1440,end)
            alpha=1
        elif j==1:alpha=m*(1-end)
        else:alpha=n*(1-end)
        if alpha<=.001:continue
        name=['tree','road','steps','lake','window','night'][j]
        zoom=1.065+.033*sin((t-104)*.9+j)
        radius=lerp(46,17,n)*(1-end)
        d.im(name+('@680' if j<2 else '@455'),X,Y,w,h,radius,alpha,z=zoom)
        if j==0 and w>580:d.im('tree@1340',X,Y,w,h,radius,rise(w,580,920),z=zoom)
        d.box(X,Y,w,h,lerp(46,17,n)*(1-end),white,.5*alpha*(1-end),1.5)
        if j<=1:
            s=p*(1-n)
            if j==0:
                d.txt('2026',X-w*.5+59,Y-h*.5+110,120,white,'d',s*(1-m),'left',stroke=2)
            badge(d,['10 月 7 日','+16 秒'][j],X-w*.5+123,Y-h*.5+74,181,white,s*m)
            d.txt(['07:34:00','07:34:16'][j],X,Y+h*.5-83,48,white,'m',s*m)
    # Glass is clear of the glyphs at rest. It follows a simulated press in motion.
    A=window(t,104.85,119.62,1.0);Y=1183+54*(1-A)
    moving=lim(1.25*(pulse(t,106.7,2.48)+pulse(t,109.1,2.75)+pulse(t,112,3.25)+pulse(t,115.1,2.56)))
    X=336+204*(m+n)-408*(u-v)
    if A:
        d.box(540,Y,646,115,58,ink,.43*A);d.box(540,Y,646,115,58,white,.67*A,1.6)
        for passno in range(2):
            for i,s in enumerate(['年','月','全部']):
                xx=336+i*204
                active=lim(1-abs(xx-X)/115)
                f=A*(1 if passno==0 else 1-moving)
                d.txt(s,xx,Y,43,gold if active>.65 else white,'b',f)
            if not passno:
                d.glass(X,Y,206+64*moving,98+55*moving,80,t*.27,1.42*moving,A,.06)
def mark(d,t):
    # The settings are from the original tree photograph's EXIF.
    k=rise(t,119.9,122.61);end=rise(t,126.6,129.25)
    d.im('tree@1410',z=1.06+.18*rise(t,119.7,127))
    d.shade(.94,.055,.64)
    a=window(t,119.8,127.95,1.18)
    header(d,t,120,'08    /    WATERMARK','玻璃水印',a)
    d.txt('样式示意',1008,108,26,white,'r',a,'right')
    y=988+102*(1-k)-68*end;w=lerp(185,894,k)
    d.glass(540,y,w,184,92,t*.52,1.25,1-end,.47)
    x=540-w/2+99
    d.im('icon',x,y,109,109,26,a=1-end)
    g=rise(t,121.1,122.65)*(1-end)
    d.txt('澄影',x+95,y-27,55,white,'b',g,'left')
    d.txt('LUCIDA',x+95,y+39,21,cream,'m',g,'left',space=2)
    d.line(505,y-41,505,y+41,2,white,.62*g)
    d.txt('14 mm   ƒ/2.4',927,y-29,46,white,'d',g,'right',stroke=.45)
    d.txt('1 / 797 s',927,y+35,31,cream,'m',g,'right')
    sub(d,'来自原片的拍摄参数',75,346,a)
def export(d,t):
    # An abstract preset stack folds into a portable JSON document.
    backdrop(d,'tree',t,.9,.55,.86)
    a=window(t,127.7,135.87,1.13)
    header(d,t,128,'09    /    PRESETS','个人方案',a)
    sub(d,'保存   /   导入   /   导出',77,347,a)
    k=rise(t,127.15,130.3);join=rise(t,130.28,133.47);out=rise(t,134.27,136.97)
    for i,(n,name) in enumerate([('lake','山色'),('night','夜行'),('tree','晨光')]):
        h=lerp(340,560,join);w=lerp(348,488,join)
        x=540+(i-1)*lerp(315,0,join)-725*out
        y=lerp(1470+135*i,806+45*sin(t*.86+.94*i),k)
        angle=((i-1)*.18-.12)*(1-join)
        op=1 if i==2 else 1-join
        d.im(n+'@720',x,y,w,h,44,op,angle)
        if i==2 and join>0:
            d.glass(x,y,488,560,45,t*.4,1,join,.51)
            d.txt('{  }',x,y-52,170,gold,'m',join)
            d.txt('.json',x,y+108,74,white,'m',join)
        if op>0:d.txt(name,x,y+85,42,white,'b',op*(1-join),rot=angle)
def duet(d,t):
    backdrop(d,'road',t,.85,.42,.89)
    # Push from the original shutter detail out to both complete screenshots.
    k=rise(t,135.28,139.57);a=window(t,138.95,143.78,1.22)
    w=lerp(1220,417,k);yc=lerp(-132,711,k)
    d.phone(lerp(540,790,k),yc,w,True)
    d.phone(lerp(-525,292,k),711+67*(1-k),417,False)
    d.txt('两端，一样顺手。',540,131,84,white,'b',a)
    for X,v in [(292,'Android'),(790,'iOS')]:d.txt(v,X,1245,35,white,'d',a,space=2)
def stack(d,t):
    # Beat-staggered photo prints fan out, then converge on the opening shot.
    backdrop(d,'night',t,.78,.56,.8)
    g=rise(t,149.45,152.87)
    for j,n in enumerate(['steps','window','night','lake','road','tree']):
        k=rise(t,142.96+j*.978,145.31+j*.978)
        if k<=0:continue
        angle=(.17*cos(j*3.4)+(1-k)*.31)*(1-g)
        x=540+(1-k)*(-1 if j%2 else 1)*650+(.8-j%3)*48*(1-g)
        y=692+(1-k)*820+39*sin(t*.56+j)*(1-g)
        w=lerp(754,1180,g);h=w*4/3
        d.im(n+'@1000',x,y,w,h,22*(1-g),k,angle,z=1.08-.05*k)
    a=window(t,143.2,152.18,.98)
    d.shade(.94*a,.035,.67*a)
    d.txt('下一张，',72,150,118,white,'b',a,'left',space=3)
    d.txt('换你来拍。',72,302,118,gold,'b',window(t,145.3,152.1,1.15),'left',space=3)
def endcard(d,t):
    k=rise(t,151.07,154.7)
    if k<1:d.im('tree@1370',z=1.12+.13*k)
    d.im('blur_tree',a=k,z=1.18)
    d.shade(.86*k,.62*k,.91*k)
    x,y=540,430
    r=lerp(616,242,k)
    d.glass(x,y,2*r,2*r,r,t*.28,1.05,k,.12)
    orbit(d,x,y,r+9,t,.63*k)
    j=ease((t-151.22)/3.55)
    w=286*j+14*pulse(t,155.92,1.42)
    d.im('icon',x,y,w,w,w*.23,j)
    d.txt('澄影相机',540,824+64*(1-k),119,white,'b',k,space=5,stroke=1.2)
    d.txt('L U C I D A     /     iOS  +  Android',540,951,31,gold,'m',k)
    a=rise(t,154,155.98)
    d.txt('开发者   雾峥奕',540,1087,42,white,'b',a,space=2)
    d.txt('github.com/Tiontec',540,1176,46,white,'d',a,space=1)
