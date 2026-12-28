"""Renderer for 3:4 film. Coordinates are in 1080 × 1440 design pixels."""
from math import *
from functools import lru_cache
from pathlib import Path
import ctypes as ct, os, subprocess
import numpy as np
from PIL import Image,ImageFont,ImageDraw,ImageFilter,ImageOps
os.chdir(Path(__file__).resolve().parent)
W=int(os.environ.get('WIDTH','1080')); H=W*4//3; S=W/1080
FPS=60; BPM=138; BEAT=60/BPM
if not Path('pixels.so').exists() or Path('pixels.cpp').stat().st_mtime>Path('pixels.so').stat().st_mtime:
    subprocess.run(['c++','-std=c++17','-O3','-ffast-math','-shared','-fPIC','pixels.cpp','-o','pixels.so'],check=True)
lib=ct.CDLL(os.path.abspath('pixels.so'))
for k,fmt in dict(setup='ii',draw='ppiifffffffffff',line='pfffffif',rect='pffffffif',shade='pifff',glass='pfffffffff',blend='ppf',globe='ppiiffffffff').items():
    f=getattr(lib,k);f.restype=None
    f.argtypes=[dict(p=ct.c_void_p,i=ct.c_int,f=ct.c_float)[i] for i in fmt]
lib.setup(W,H)
ink='#0a0c10'; gold='#ffce39'; white='#fffefa'; cream='#fff4d8'; gray='#b2b9c5'
def lim(t): return min(1.,max(0.,t))
def e(t):
    t=lim(t);return t*t*t*(t*(t*6-15)+10)
def rise(t,a,b):return e((t-a)/(b-a))
def ease(t):return 1-(1-lim(t))**4
def window(t,a,b,d=.68):return rise(t,a,a+d)*(1-rise(t,b-d,b))
def lerp(a,b,k):return a+(b-a)*k
def seq(t,*keys):
    a,b=keys[0]
    for x,y in keys[1:]:
        if t<=x:return lerp(b,y,rise(t,a,x))
        a,b=x,y
    return b
@lru_cache(None)
def color(s):return int.from_bytes(bytes.fromhex(s[1:]+'ff'),'little',signed=True)
class Pic:
    def __init__(self,im):
        self.w,self.h=im.size;self.r=self.w/self.h
        self.ar=np.ascontiguousarray(im.convert('RGBA').convert('RGBa'),dtype=np.uint8)
        self.p=self.ar.ctypes.data
def photo(n):
    p=Path('assets/'+n+'.jpg')
    return Image.open(p if p.exists() else p.with_suffix('.png')).convert('RGB')
def outimg(im):return Image.fromarray(im).convert('RGB')
@lru_cache(None)
def pic(n):
    if '@' in n:
        # Stable per-shot prefilter. Keep moving leaves, rails and rooflines below Nyquist.
        n,size=n.split('@')
        original=pic(n)
        width=min(original.w,int(size))
        im=Image.fromarray(original.ar).resize((width,round(width/original.r)), Image.Resampling.LANCZOS)
    elif n in ['phone_ios','phone_android']:
        ios=n.endswith('ios'); ui=np.array(photo(n[6:]))
        # Only fill the black preview. The screen grid and all controls are from the supplied PNG.
        x=ui.shape[1];y=370 if ios else 358;h=(1702 if ios else 1780)-y
        v=np.array(ImageOps.fit(photo('road' if ios else 'tree'),(x,h),Image.Resampling.LANCZOS))
        hole=ui[y:y+h]
        mask=np.max(hole,axis=2)<11
        # Interpolate luma to keep the original grid visible.
        if not ios:
            m=(np.max(hole,axis=2)<105)
            m[1420:]=False
            v=(255-((255-v.astype(np.int32))*(255-hole)/255)).astype(np.uint8)
            mask=m
        hole[mask]=v[mask];im=Image.fromarray(ui)
    elif n.startswith('blur_'):
        im=ImageOps.fit(photo(n[5:]),(324,432)).filter(ImageFilter.GaussianBlur(30))
    elif n in ['amber','blue','mono']:
        a=np.array(photo('road').resize((1440,1920),Image.Resampling.LANCZOS)).astype(np.float32)/255
        g=(a @ np.array([.21,.72,.07],dtype=np.float32))[:,:,None]
        if n=='amber':a=np.maximum(0,a*1.43-g*.43)**1.07*[1.16,.97,.79]+[.05,.023,.011]
        elif n=='blue':a=a**1.16*[.71,.95,1.24]+[.011,.04,.078]
        else:a=np.repeat(g**1.12,3,axis=2)*1.06
        im=Image.fromarray(np.nan_to_num(a*255).clip(0,255).astype('uint8'))
    else:
        im=photo(n)
        if n not in ('road','tree'):im.thumbnail((1800,2400),Image.Resampling.LANCZOS)
    return Pic(im)
@lru_cache(None)
def font(face,sz):
    return ImageFont.truetype('fonts/'+{'b':'Bold.otf','r':'Regular.otf','m':'Mono.ttf','d':'Display.ttf'}[face],sz)
@lru_cache(450)
def letters(t,sz,face,col,space,stroke):
    q=1.45 if sz>65 else 2
    f=font(face,round(q*sz)); stroke=round(stroke*q)
    if space:
        pts=[];x=0
        for s in t:
            pts.append((x,s));x+=f.getlength(s)+q*space
    else:pts=[(0,t)];x=f.getlength(t)
    im=Image.new('RGBA',(int(x+sz*q*1.2)+8,int(sz*q*2.2)+10))
    d=ImageDraw.Draw(im)
    for offset,s in pts:d.text((sz*q*.48+offset,sz*q*1.45),s,font=f,fill=col,stroke_width=stroke,anchor='ls')
    im=im.crop(im.getbbox());imw=im.width/q;imh=im.height/q
    return Pic(im),imw,imh
class Frame:
    def __init__(self,c=ink):
        self.buf=np.empty((H,W,4),dtype=np.uint8)
        self.p=self.buf.ctypes.data
        self.buf.view(np.int32)[:]=color(c)
    def im(self,img,x=540,y=720,w=1080,h=1440,r=0,a=1,rot=0,z=1,fx=.5,fy=.5,crop=None):
        if w<.5 or h<.5 or a<=.002:return
        p=pic(img) if type(img)==str else img
        if crop:fx,fy,uw,vh=crop
        else:
            uw=min(1,w/h/p.r)/z;vh=min(1,h/w*p.r)/z
            fx=fx*(1-uw)+uw*.5;fy=fy*(1-vh)+vh*.5
        lib.draw(self.p,p.p,p.w,p.h,x*S,y*S,w*S,h*S,min(w*.5,h*.5,r)*S,rot,lim(a),fx,fy,uw,vh)
    def txt(self,t,x,y,sz,c=white,face='b',a=1,anchor='center',scale=1,space=0,rot=0,stroke=0,fit=1040):
        if not t.strip() or a<.005 or scale<.001:return
        p,w,h=letters(t,sz,face,c,space,stroke)
        scale=min(scale,fit/w);w*=scale;h*=scale
        if anchor=='left':x+=w/2
        if anchor=='right':x-=w/2
        self.im(p,x,y,w,h,a=a,rot=rot)
    def line(self,x,y,X,Y,w=2,c=white,a=1):
        if a>0:lib.line(self.p,x*S,y*S,X*S,Y*S,w*S,color(c),lim(a))
    def box(self,x,y,w,h,r,c=white,a=1,b=0):
        if a>0 and min(w,h)>.2:lib.rect(self.p,x*S,y*S,w*S,h*S,min(w*.5,h*.5,r)*S,b*S,color(c),lim(a))
    def dot(self,x,y,r,c=white,a=1,b=0):
        self.box(x,y,r*2,r*2,r,c,a,b)
    def glass(self,x,y,w,h,r,ph=0,power=1,a=1,tint=.15):
        if min(w,h)>4 and a>.002:lib.glass(self.p,x*S,y*S,w*S,h*S,min(w/2,h/2,r)*S,ph,power,lim(a),tint)
    def shade(self,t=0,m=0,b=0,c=ink):lib.shade(self.p,color(c),t,m,b)
    def mix(self,other,f):lib.blend(self.p,other.p,f)
    def sphere(self,n,x,y,r,yaw,tilt,k,g,a):
        p=pic(n);lib.globe(self.p,p.p,p.w,p.h,x*S,y*S,r*S,yaw,tilt,k,g,lim(a))
    def save(self,path):outimg(self.buf).save(path,quality=93)
    def ticks(self,x,y,r,n,offset=0,a=1,span=pi,major=6,sz=1,c=white):
        for i in range(n):
            v=(tau*i/n+offset+pi)%tau-pi
            if abs(v)>span:continue
            m=i%major==0
            l=(32 if m else 13)*sz
            self.line(x+r*sin(v),y-r*cos(v),x+(r+l)*sin(v),y-(r+l)*cos(v),(3.2 if m else 1.7)*sz,c,a*(.99 if m else .69))
    def phone(self,x,y,w,ios=True,a=1,rot=0):
        h=w*2556/1179;r=w*.125
        if rot==0:
            for dl,col in [(22,'#36383c'),(18,'#d2d0c8'),(13,'#595954'),(11,'#050607')]:
                b=dl*w/455;self.box(x,y,w+b*2,h+b*2,r+b,col,a)
        name='phone_ios' if ios else 'phone_android'
        # Fixed preview for small displays, high-resolution texture for closeups.
        self.im(name+'@600' if w<=500 else name,x,y,w,h,r,a,rot)
        if 500<w<774:self.im(name+'@600',x,y,w,h,r,a*(1-rise(w,500,774)),rot)
