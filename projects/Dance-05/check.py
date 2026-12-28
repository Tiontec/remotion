"""Decode every frame and flag isolated black, white and one-frame flashes."""
import numpy as np,subprocess as sp,sys,json
from pathlib import Path
f=sys.argv[1]
probe=json.loads(sp.check_output(['ffprobe','-loglevel','error','-show_streams','-show_format','-show_chapters','-of','json',f]))
v=next(s for s in probe['streams'] if s['codec_type']=='video')
a=next(s for s in probe['streams'] if s['codec_type']=='audio')
assert v['width']*4==v['height']*3 and v['avg_frame_rate']=='60/1'
assert v['codec_name']=='h264' and a['codec_name']=='aac' and a['channels']==2
assert abs(float(a['duration'])-float(v['duration']))<.045
p=sp.Popen(['ffmpeg','-v','error','-xerror','-threads','2','-filter_threads','1','-i',f,'-vf','scale=108:144:flags=area,format=gray','-pix_fmt','gray','-f','rawvideo','pipe:1'],stdout=sp.PIPE)
from PIL import Image,ImageDraw
frames=[];mean=[];step=[];flashes=[]
targets=[230,256,386,500,1336,1390,1696,1731,2003,2199,2494,2764,2976,3190]
strip=Image.new('L',(108*9,157*len(targets)))
while True:
    b=p.stdout.read(108*144)
    if not b:break
    x=np.frombuffer(b,dtype=np.uint8).astype('float32')
    mean.append(float(x.mean()))
    step.append(float(abs(frames[-1]-x).mean()) if frames else 0.)
    if len(frames)>=2:
        isolation=min(step[-2],step[-1])-float(abs(x-frames[-2]).mean())
        if isolation>10:flashes.append(len(mean)-2)
    idx=len(mean)-1
    for i,f0 in enumerate(targets):
        if abs(idx-f0)<=4:
            strip.paste(Image.frombytes('L',(108,144),b),((idx+4-f0)*108,i*157))
            ImageDraw.Draw(strip).text(((idx+4-f0)*108,i*157+143),str(idx),fill=255)
    frames=(frames+[x])[-2:]
assert p.wait()==0
if v['width']==1080:
    strip.save('notes/motion.jpg',quality=92)
    top=[]
    for i in np.argsort(step)[::-1]:
        if all(abs(int(i)-x['frame'])>18 for x in top):
            top.append(dict(frame=int(i),second=round(i/60,4),delta=round(step[i],3)))
            if len(top)==12:break
    data=dict(frame_count=len(mean),largest_mean_luma_change=float(np.abs(np.diff(mean)).max()),joins=[dict(frame=i,delta=round(step[i],3),nearby=[round(x,3) for x in step[i-2:i+3]]) for i in [230,256,500,1696,2976]],peaks=top)
    Path('notes/joins.json').write_text(json.dumps(data,indent=2))
assert len(mean)==3624
result=dict(video=v['codec_name'],dimensions=[v['width'],v['height']],fps=v['avg_frame_rate'],video_seconds=float(v['duration']),audio_seconds=float(a['duration']),audio=a['codec_name'],channels=a['channels'],frames=len(mean),chapters=len(probe['chapters']),darkest=round(min(mean),2),brightest=round(max(mean),2),largest_frame_delta=round(max(step),2),largest_delta_index=int(np.argmax(step)),possible_single_frame_flashes=flashes,black_or_white_frames=sum(i<4 or i>250 for i in mean))
print(json.dumps(result,indent=2))
assert result['black_or_white_frames']==0 and not flashes
