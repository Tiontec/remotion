"""Create a separate thumbnail with both of the supplied user interfaces."""
from film import *
def cover():
    d=Frame()
    d.im('tree@1420',z=1.2)
    d.im('blur_road',a=.45)
    d.shade(.94,.37,.88)
    d.glass(540,960,922,922,461,-.79,1.05,1,.08)
    orbit(d,540,960,478,5,.71)
    d.txt('L U C I D A    /    0 1',540,90,29,gold,'m',space=2)
    d.txt('澄影相机',540,245,173,white,space=10,stroke=1.4)
    d.txt('非线性变焦   ·   360° 全景   ·   双摄片门全开',540,397,39,cream,'b')
    for x,ios in [(316,False),(764,True)]:
        d.phone(x,990,370,ios)
        d.txt('iOS' if ios else 'Android',x,516,34,white,'d',space=1,stroke=.45)
    d.save('notes/Cover.jpg')
if __name__=='__main__':cover()
