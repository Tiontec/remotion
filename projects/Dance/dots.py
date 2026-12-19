"""A single ensemble of 6,884 identities, from the drum to a stereo orbit, the count and the screen."""
from art import *
from device import matrix
from PIL import Image, ImageDraw, ImageFont

def build():
    N=sum(1 for x in open('data/ios.txt'))
    assert N==6884
    rng=np.random.default_rng(681117)
    # Point sources are actual logwheel marks, sampled along their radial length.
    index=rng.integers(-36,37,N)
    a=index*.46*log(18)/146
    r=885-rng.uniform(14,55,N)
    source=np.stack([r*np.sin(a),1020-r*np.cos(a),rng.uniform(-2,2,N)],1)
    phase=rng.uniform(0,pi*2,N)
    part=np.arange(N)%2
    cloud=rng.normal(0,1,(N,3))
    impulse=rng.uniform(.05,1,N)
    # Sample the positive shape, keeping the holes of the numerals empty.
    img=Image.new('L',(1080,1440))
    ImageDraw.Draw(img).text((540,682),'6884',font=ImageFont.truetype('assets/fonts/Display.ttf',382),fill=255,anchor='mm')
    y,x=np.nonzero(np.asarray(img)>150)
    idx=rng.choice(len(x),N,False)
    mask=np.stack([x[idx]-540,y[idx]-720,rng.normal(0,4,N)],1)
    edge=phase
    wrap=np.stack([np.sign(np.sin(edge))*161+64*np.sin(edge),-np.sign(np.cos(edge))*431-64*np.cos(edge),13*cloud[:,2]],1)
    for i in range(4):
        ix=(np.arange(N)%4)==i
        if i<2:wrap[ix,0]=(-1)**i*225;wrap[ix,1]=rng.uniform(-431,431,sum(ix))
        else:wrap[ix,1]=(-1)**i*495;wrap[ix,0]=rng.uniform(-161,161,sum(ix))
    return source,phase,part,cloud,impulse,mask,wrap
source,phase,part,cloud,impulse,mask,wrap=build()
def swarm(f):
    coalesce=step(f,2052,2140)
    spin=step(f,1937,2017)
    collapse=step(f,2215,2268)
    arrival=step(f,2254,2314)
    if f<2254:
        glow(420,707,870,0x40326F,.38*spin)
    glow(525,693,568,0x4D408E,.27*spin*(1-arrival))
    a=phase+(f-1982)*.027+part*pi
    ribbon=np.stack((424*np.sin(a),196*np.sin(2*a)+part*66-33,206*np.cos(a)),1)
    ribbon+=cloud*impulse[:,None]*27
    # Spring-like field in three dimensions. Identity and depth persist through both formations.
    theta=(phase+spin*2*pi+.04*(f-1982))
    lift=np.sin(spin*pi)**1.4
    vortex=np.stack([np.cos(theta)*310*impulse,np.sin(theta)*430*impulse,cloud[:,1]*391],1)
    pts=source*(1-spin)+ribbon*spin+lift*vortex
    boom=np.sin(coalesce*pi)
    pts=pts*(1-coalesce)+mask*coalesce+boom*(cloud*impulse[:,None]*[157,265,238])
    pts=pts*(1-collapse)+wrap*collapse+np.sin(collapse*pi)*cloud*[87,120,130]
    rot=matrix(-29*sin((f-1990)*.031)*spin*(1-coalesce)+17*collapse,
               (1-coalesce)*17*spin*sin((f-1990)*.04),12*lift+8*(1-coalesce)*spin*sin((f-1990)*.05)-7*collapse)
    pts=pts@rot.T
    pts[:,0]-=212*collapse
    z=1240/np.maximum(310,1240-pts[:,2])
    xy=pts[:,:2]*z[:,None]+[540,720]
    alive=unit(f,1935,1962)*(1-arrival)
    visible=(abs(xy[:,0]-540)<560)&(abs(xy[:,1]-720)<750)
    if f>=2254: visible&=(impulse>arrival)
    for j,shade in enumerate([sun,ice]):
        for i,(lo,hi) in enumerate([(0,.96),(.96,1.16),(1.16,5)]):
            ix=visible&(part==j)&(z>=lo)&(z<hi)
            c=shade if j==0 or coalesce<.78 or collapse>.45 else 0xFFF8B9
            points(xy[ix],c,[.48,.94,.83][i]*alive,[3,5.1,7.1][i]*(1+.12*beat(f)),False)
    if f>=1982 and f<2254:
        darken=step(f,1982,2017)*(1-step(f,2209,2254))
        panel(0,0,1080,472,linear(0,0,0,472,[(ink,.84*darken),(ink,.69*darken),(ink,0)],[0,.76,1]))
        panel(0,985,1080,305,linear(0,985,0,1290,[(ink,0),(ink,.82*darken),(ink,.3*darken)]))
        alpha=fast(f,1982,2018)*(1-step(f,2209,2243))
        header(f,'03','逐帧验证','SWIFT + KOTLIN',amount=alpha)
        middle(540,298,'双端变焦曲线',85,pale,a=alpha)
        middle(540,381,'iOS 6.6.0     /     Android 4.0.7',40,muted,'s',alpha)
        q=(1-step(f,2052,2090))*alpha
        if q>0:
            for x,title,c in [(256,'Swift',sun),(800,'Kotlin',ice)]:
                middle(x,1076,title,62,c,'s',q)
        q=fast(f,2098,2141)*alpha
        middle(540,967,'组模拟采样',51,pale,a=q)
        middle(540,1040,'5 种刷新率下的曲线数值吻合',32,muted,a=q)
        for i,hz in enumerate(['24','30','60','90','120']):
            x=167+178*i
            a=fast(f,2015+i*22,2036+i*22)*alpha
            middle(x,1163,hz,47,pale,'m',a)
            middle(x,1202,'Hz',26,ice,'m',a)
def close(f):
    from shots import hero
    bg(ink)
    a=fast(f,2254,2334)
    glow(349,666,819,0x645AA8,.59*a)
    for i in range(4):
        arc(331,719,421+i*34,116+f*.025+i*29,340+f*.025+i*29,ice,.37*a,1.6)
    if f<2314:swarm(f)
    draw(arrimage(hero(f,False)),a=fast(f,2254,2280))
    a=fast(f,2280,2344)
    x=647
    save();clip(x,415,162,162,39)
    draw('assets/icon.png',x,415,162,162,a);reset()
    letters(f,2290,x-4,777,'澄影',175,pale,'c',-7,7,39)
    letters(f,2310,x,894,'丝滑变焦',77,sun,'c',-1,3,32)
    line(x,941,x+352*fast(f,2324,2386),941,pale,.42*a,2)
    label(x,1018,'iOS   /   Android',43,pale,'s',a=fast(f,2334,2376))
    if f>2370 and f<2453:
        u=unit(f,2370,2453);glow(x+340*u,940,65,sun,.48*sin(pi*u));circ(x+340*u,941,5,sun,sin(pi*u))
