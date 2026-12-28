"""Contact sheet built from the delivered MP4, not from scene previews."""
import subprocess as sp, sys, io
from PIL import Image, ImageDraw,ImageFont
from timeline import sec
times=[-2.9,3.8,10.3,12.9,18.7,25,27.7,35.7,45.3,51.6,56.2,60.8,68.5,76.6,80.3,83.5,89.5,96.6,105.8,109.5,117,123.5,128.8,133.8]
def font(f,n):return ImageFont.truetype('fonts/'+f,n)
w,h=360,480
c='#123cbb'
im=Image.new('RGB',(w*4+100,6*(h+54)+185),'#f8f6ef');d=ImageDraw.Draw(im)
d.text((32,86),'Lucida',font=font('Italic.ttf',107),anchor='lm',fill=c)
d.text((370,92),'光的去向',font=font('Song.otf',66),anchor='lm',fill=c)
d.text((1510,95),'FIELD NOTES    /    02',font=font('Mono.ttf',32),anchor='rm',fill=c)
for i,b in enumerate(times):
    t=round(sec(b)*60)/60
    data=sp.check_output(['ffmpeg','-v','error','-threads','1','-filter_threads','1','-ss',str(t),'-i',sys.argv[1],'-frames:v','1','-vf',f'scale={w}:{h}:flags=lanczos','-c:v','png','-f','image2pipe','pipe:1'])
    v=Image.open(io.BytesIO(data))
    x=26+i%4*(w+16);y=159+i//4*(h+54);im.paste(v,(x,y))
    d.line((x,y-3,x+w,y-3),width=2,fill=c)
    d.text((x+1,y+501),f'{i+1:02d}     {t//60:02.0f}:{int(t)%60:02d}.{round(t*100)%100:02d}',font=font('Mono.ttf',20),anchor='lm',fill=c)
im.save(sys.argv[2],quality=94,subsampling=0)
