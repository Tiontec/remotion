"""Write two OTIO timelines using a common video file and separate PCM stems."""
import sys, os, subprocess as sp
from pathlib import Path
import opentimelineio as ot

master=Path(sys.argv[1]).resolve()
os.chdir(Path(__file__).resolve().parents[1])
base=Path('build')
base.mkdir(exist_ok=True)
s=ot.schema
def tr(start,end):
    return ot.opentime.TimeRange(ot.opentime.RationalTime(start,60),ot.opentime.RationalTime(end-start,60))
full=tr(0,1885)
name='picture.mp4'
sp.run(['ffmpeg','-v','error','-y','-i',master,'-map','0:v:0','-c:v','copy','-an','-map_metadata','-1','-movflags','+faststart',base/name],check=True)
bounds=[0,153,387,472,720,914,1094,1219,1440,1579,1645,1885]
labels=['机身与镜片','点按 3× 实拍','三段动作','录屏曲线','临界阻尼','转盘 9× 实拍','镜筒穿行','跟随模拟','双端逐帧比对','实机界面与悬浮变焦条','图标分层与落版']
for edit,tracks in [
    ('Mandarin',[('voice','02 中文解说'),('music','03 旁白下的音乐'),('foley','04 刻度和转场')]),
    ('Music',[('score','02 原速音乐'),('ticks','03 刻度和转场')])]:
    tl=s.Timeline(name='澄影 · 丝滑变焦 / '+edit,global_start_time=ot.opentime.RationalTime(0,60))
    v=s.Track(name='01 画面',kind=s.TrackKind.Video)
    for label,start,end in zip(labels,bounds,bounds[1:]):
        v.append(s.Clip(name=label,media_reference=s.ExternalReference(target_url=name,available_range=full),source_range=tr(start,end)))
    tl.tracks.append(v)
    for file,display in tracks:
        a=s.Track(name=display,kind=s.TrackKind.Audio)
        a.append(s.Clip(name=display,media_reference=s.ExternalReference(target_url=file+'.wav',available_range=full),source_range=full))
        tl.tracks.append(a)
    path=str(base/('Dance-'+edit+'.otio'))
    ot.adapters.write_to_file(tl,path)
    rt=ot.adapters.read_from_file(path)
    assert len(rt.tracks)==len(tracks)+1 and len(rt.tracks[0])==11
    for track in rt.tracks:
        assert track.duration().rescaled_to(60).value==1885
        for clip in track:
            assert (base/clip.media_reference.target_url).is_file()
    print('OTIO',edit,'read back, 11 clips,',len(tracks),'PCM tracks, 1885 frames.')

