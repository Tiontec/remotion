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
p=sp.Popen(['ffmpeg','-v','error','-xerror','-threads','2','-i',f,'-vf','scale=108:144:flags=area,format=gray','-pix_fmt','gray','-f','rawvideo','pipe:1'],stdout=sp.PIPE)
frames=[];mean=[];step=[];flashes=[]
while True:
    b=p.stdout.read(108*144)
    if not b:break
    x=np.frombuffer(b,dtype=np.uint8).astype('float32')
    mean.append(float(x.mean()))
    step.append(float(abs(frames[-1]-x).mean()) if frames else 0.)
    if len(frames)>=2:
        isolation=min(step[-2],step[-1])-float(abs(x-frames[-2]).mean())
        if isolation>10:flashes.append(len(mean)-2)
    frames=(frames+[x])[-2:]
assert p.wait()==0
assert len(mean)==4230
result=dict(video=v['codec_name'],dimensions=[v['width'],v['height']],fps=v['avg_frame_rate'],video_seconds=float(v['duration']),audio_seconds=float(a['duration']),audio=a['codec_name'],channels=a['channels'],frames=len(mean),chapters=len(probe['chapters']),darkest=round(min(mean),2),brightest=round(max(mean),2),largest_frame_delta=round(max(step),2),largest_delta_index=int(np.argmax(step)),possible_single_frame_flashes=flashes,black_or_white_frames=sum(i<4 or i>250 for i in mean))
print(json.dumps(result,indent=2))
assert result['black_or_white_frames']==0 and not flashes
