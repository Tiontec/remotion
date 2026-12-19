"""Create an optional OpenTimelineIO edit with relative, self-contained media."""
import sys,os,subprocess as sp
from pathlib import Path
import opentimelineio as ot
import numpy as np
from scipy.io import wavfile
args=sys.argv
master=Path(args[1]).resolve()
os.chdir(Path(__file__).resolve().parents[1])
BASE=Path('build')
BASE.mkdir(exist_ok=True)
s=ot.schema
def tr(start,end):
    return ot.opentime.TimeRange(ot.opentime.RationalTime(start,60),ot.opentime.RationalTime(end-start,60))
full=tr(0,2502)
tl=s.Timeline(name='Dance · 澄影丝滑变焦',global_start_time=ot.opentime.RationalTime(0,60))
v=s.Track(name='01 画面',kind=s.TrackKind.Video)
name='picture.mp4'
sp.run(['ffmpeg','-v','error','-y','-i',master,'-map','0:v:0','-c:v','copy','-an','-map_metadata','-1','-movflags','+faststart',BASE/name],check=True)
bounds=[0,194,490,614,987,1220,1484,1655,1982,2254,2502]
labels=['机身与镜片','点按 3× 实拍','数字与三段动作','录屏曲线','临界阻尼','转盘 9× 实拍','镜筒穿行','实装跟随模拟','双端逐帧比对','澄影片尾']
for label,start,end in zip(labels,bounds,bounds[1:]):
    clip=s.Clip(name=label,media_reference=s.ExternalReference(target_url=name,available_range=full),source_range=tr(start,end))
    v.append(clip)
tl.tracks.append(v)
for file,display in [('voice','02 中文解说'),('music','03 背景音乐'),('foley','04 刻度和转场')]:
    a=s.Track(name=display,kind=s.TrackKind.Audio)
    a.append(s.Clip(name=display,media_reference=s.ExternalReference(target_url=file+'.wav',available_range=full),source_range=full))
    tl.tracks.append(a)
ot.adapters.write_to_file(tl,str(BASE/'Dance.otio'))
reload=ot.adapters.read_from_file(str(BASE/'Dance.otio'))
assert len(reload.tracks)==4 and len(reload.tracks[0])==10
for track in reload.tracks:
    assert track.duration().rescaled_to(60).value==2502
    for clip in track:
        assert (BASE/clip.media_reference.target_url).is_file()
print('OTIO read back, 10 video clips, 3 PCM tracks, 2502 frames.')
