"""Master frame clock. Local coordinates preserve the first film's source data."""
from shots import *
from plates import folds,emblem
from dots import swarm
from device import matrix
from optics import flight
from scipy.interpolate import PchipInterpolator

def curve(keys,values):
    p=PchipInterpolator(keys,values)
    return lambda t:float(p(clamp(t,keys[0],keys[-1])))
opening=curve([0,14,55,83,111,153],[0,19,77,110,155,210])
insert=curve([387,403,416,430,451,472],[490,508,517,542,570,614])
draw_curve=curve([472,513,554,590,609,631,651,692,720],[614,694,771,824,864,891,929,959,987])
turntable=curve([1219,1274,1357,1399,1440],[1655,1740,1857,1935,1982])
dust=curve([1440,1469,1495,1518,1556,1579,1610],[1982,2044,2085,2140,2215,2254,2314])
# This is a separate camera dolly. The three screen coordinates, optical centre and crop
# remain parameterised in millimetres in the same coordinate space as the device.
def screen_matrix(yaw,pitch,roll,s,ox,oy,depth=0,mag=1,shift=0):
    # Local unit == one texture pixel, with origin in the middle of the 10-stop zoom strip.
    factor=65.09/1179
    origin=np.array([0.,(1785-1278)*141.08/2556,-3.965-depth])
    mat=np.diag([-factor*mag,factor*mag,1.])
    mat[:,2]=origin
    m=matrix(yaw,pitch,roll)@mat*s
    denom=np.array([0.,0.,1.])-m[2]/2050
    h=np.stack([m[0]+(ox+shift)*denom,m[1]+oy*denom,denom])
    G.c.concat(sk.Matrix.MakeAll(*(h/h[2,2]).ravel()))

def lift_strip(rig,f,u):
    if u<=0:return
    a=fast(u,0,.27)
    save();screen_matrix(*rig,depth=.05)
    panel(-555,-79,1110,158,0x010101,a,79)
    for x in (-196.5,196.5):line(x,-79,x,79,pale,.36*a,2.8)
    reset()
    save()
    screen_matrix(*rig,depth=17*u,mag=1+.12*u,shift=20*u)
    for i in range(6,0,-1):
        panel(-553-3*i*u,-77+i*6*u,1106+6*i*u,155+3*i*u,0x00000D,.072*u,79)
    for i,c in enumerate((0x999AD6,0x4E4864,0x363748,0xC0C2EC)):
        panel(-553-2*(4-i)*u,-77+3*(4-i)*u,1106,155,c,a,77.5)
    save()
    clip(-553.5,-78,1107,156,78)
    draw('assets/screen.png',-553.5,-78,1107,156,a,src=(36,1707,1107,156))
    k=mix(-840,890,step(f,1595,1650))
    panel(-558,-79,1116,158,linear(k-280,10,k+160,110,[(ice,0),(ice,.18*u),(pale,0)]))
    reset()
    panel(-553,-77,1106,155,0xE3E0FF,.82*u,77,2.6)
    reset()

def finale(f):
    enter=step(f,1579,1610)
    sweep=fast(f,1579,1640)
    pull=step(f,1623,1700)
    sit=step(f,1698,1786)
    tail=step(f,1786,1884)
    yaw=128+30*sweep+28*pull-9*sit-1*tail
    pitch=10-17*sweep+15*pull-6*sit-1*tail
    roll=-7-7*sweep+16*pull+1*sit-.75*tail
    scale_=6.6+5.95*sweep-5.42*pull+.22*sit-.055*tail
    ox=330+120*sweep-180*pull+43*sit
    oy=720-199*sweep+200*pull
    rig=(yaw,pitch,roll,scale_,ox,oy)
    bg(ink)
    folds(f,enter)
    if f<1610:swarm(dust(f))
    focus=step(f,1645,1677)*(1-step(f,1714,1766))
    reveal=fast(f,1579,1601)
    if f>=1580:
        handset=gear(G.w).draw(f/60,yaw,pitch,roll,scale_,(35.725,73.73,0),(ox,oy))
        draw(arrimage(handset),a=reveal*(1-.78*focus))
        u=step(f,1595,1620)*(1-step(f,1634,1656))
        lift_strip(rig,f,u)
    if f>=1645:
        appear=fast(f,1645,1684)
        explode=step(f,1645,1668)*(1-step(f,1678,1721))
        shrink=step(f,1708,1768)
        x=532+488*(1-appear)+282*shrink
        y=699-358*(1-appear)-227*shrink
        side=60+567*appear-326*shrink
        angle=explode*48-6*(1-shrink)
        save()
        if appear<1:
            G.c.saveLayerAlpha(None,round(255*min(appear*1.8,1)))
        emblem(f,x,y,side,explode,angle,explode*-19+4*sin(pi*shrink))
        if appear<1:reset()
        reset()
    if f>=1738:
        x=627
        letters(f,1738,x,853,'澄影',185,pale,'c',-6,6,33)
        letters(f,1753,x+8,970,'丝滑变焦',86,sun,'c',-1,3,28)
        u=fast(f,1761,1802)
        if u>0:line(x+11,1019,x+11+343*u,1019,pale,.5*u,2.1)
        middle(811,1093,'iOS   /   Android',41,pale,'s',fast(f,1773,1811))
        r=unit(f,1776,1842)
        if 0<r<1:
            glow(x+10+342*r,1019,70,sun,.53*sin(pi*r))
            circ(x+10+342*r,1019,5,sun,sin(pi*r))

def frame(t):
    G.frame=t
    if t<153:intro(opening(t))
    elif t<387:evidence(0,False)
    elif t<472:multiply(insert(t))
    elif t<720:graph(draw_curve(t))
    elif t<914:tap_demo(t+286)
    elif t<1094:evidence(0,True)
    elif t<1219:flight(mix(1484,1655,unit(t,1094,1219)))
    elif t<1440:dial_demo(turntable(t))
    elif t<1579:
        bg(ink);swarm(dust(t))
    else:finale(t)

