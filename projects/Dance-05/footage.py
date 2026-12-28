"""Timeline interpolation for local, constant frame rate video assets. No network."""
from studio import *
import json, atexit
class Stream:
    def __init__(self,key):
        self.path=f'assets/{key}.mp4'
        meta=json.loads(subprocess.check_output(['ffprobe','-v','error','-select_streams','v:0','-show_streams','-of','json',self.path]))['streams'][0]
        self.w,self.h=meta['width'],meta['height']
        self.count=int(meta['nb_frames'])
        self.fps=float(meta['r_frame_rate'].split('/')[0])
        self.pos=-1; self.dec=None;self.frames={}
        self.tmp=np.empty((self.h,self.w,4),dtype=np.uint8)
        atexit.register(self.close)
    def close(self):
        if self.dec is not None:
            self.dec.stdout.close()
            if self.dec.poll() is None:self.dec.terminate()
            self.dec.wait()
            self.dec=None
    def read(self,n):
        if n in self.frames:return self.frames[n]
        if self.dec is None or n<self.pos or n-self.pos>24:
            self.close()
            self.dec=subprocess.Popen(['ffmpeg','-v','quiet','-nostdin','-threads','1','-filter_threads','1','-ss',str(n/self.fps),'-i',self.path,'-an','-pix_fmt','rgba','-f','rawvideo','pipe:1'],stdout=subprocess.PIPE)
            self.pos=n-1
        while self.pos<n:
            a=np.empty_like(self.tmp)
            if self.dec.stdout.readinto(a)!=a.nbytes:raise EOFError((self.path,n,self.pos))
            self.pos+=1
            if len(self.frames)>3:self.frames.pop(min(self.frames))
            self.frames[self.pos]=a
        return self.frames[n]
    def at(self,s):
        k=min(self.count-1,max(0,s*self.fps));n=int(k);f=k-n
        a=self.read(n)
        if f>.002:
            b=self.read(n+1)
            lib.tween(self.tmp.ctypes.data,a.ctypes.data,b.ctypes.data,self.w*self.h,f)
            a=self.tmp
        p=object.__new__(Pic);p.w=self.w;p.h=self.h;p.r=p.w/p.h;p.ar=a;p.p=a.ctypes.data
        return p
@lru_cache(None)
def stream(key):return Stream(key)
def clip(key,s):return stream(key).at(s)
