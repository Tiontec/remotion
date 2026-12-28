"""Sample the encoded movie for visual review and make a numbered contact sheet."""
from pathlib import Path
import subprocess as sp,sys
from PIL import Image,ImageFont,ImageDraw
from timeline import FPS,BEAT
samples=[(5,'澄影相机'),(12.5,'双端取景'),(21.8,'非线性变焦'),(36.8,'圆圈定位'),
         (46.8,'全景球面'),(61.35,'双摄片门全开'),(67,'上下分屏'),(77.35,'专业模式'),
         (85.2,'调色盘'),(92.7,'实况照片'),(99.2,'液态玻璃'),(114.8,'相册导航'),
         (125.2,'玻璃水印'),(133.6,'方案导出'),(150.2,'六张实拍'),(158.5,'开源信息')]
expr='+'.join(f'eq(n,{round(b*BEAT*FPS)})' for b,_ in samples)
arg=['ffmpeg','-v','error','-threads','2','-i',sys.argv[1],'-an','-vf',f"select='{expr}',scale=360:480:flags=lanczos,format=rgb24",'-fps_mode','vfr','-f','rawvideo','pipe:1']
b=sp.check_output(arg)
w,h=360,480
assert len(b)==w*h*3*len(samples)
bg=Image.new('RGB',(1580,2318),'#0B0D11')
draw=ImageDraw.Draw(bg)
def ty(s,x,y,f='Bold.otf',sz=25,c='#fcfcfc',anchor='lm'):
    draw.text((x,y),s,font=ImageFont.truetype('fonts/'+f,sz),fill=c,anchor=anchor)
ty('澄影相机   /   第一期',40,64,sz=46)
ty('LUCIDA     3:4   /   60 FPS',1540,64,'Mono.ttf',26,'#ffce39','rm')
for i,(beat,name) in enumerate(samples):
    x=40+(i%4)*380;y=135+(i//4)*546
    img=Image.frombytes('RGB',(w,h),b[w*h*3*i:w*h*3*(i+1)])
    bg.paste(img,(x,y))
    t=int(beat*BEAT)
    ty(f'{t//60:02d}:{t%60:02d}',x,y+h+26,'Mono.ttf',21,'#ffce39')
    ty(name,x+91,y+h+26,sz=23)
bg.save('notes/Storyboard.jpg',quality=93,subsampling=0)
