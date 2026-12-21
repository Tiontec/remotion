"""Rebuild the OpenTimelineIO edit using relative, local, real-time media."""

from pathlib import Path
from sys import argv
import subprocess as sp, json, soundfile as sf, numpy as np
import opentimelineio as ot

s = ot.schema
root = Path("build")


def tr(start, end):
    return ot.opentime.TimeRange(
        ot.opentime.RationalTime(start, 60), ot.opentime.RationalTime(end - start, 60)
    )


def clip(file, display, u, v):
    return s.Clip(
        name=display,
        media_reference=s.ExternalReference(target_url=file, available_range=tr(0, 4800)),
        source_range=tr(u, v),
    )


labels = "机身与湖畔 双端相机 点按变焦 转盘控焦 构图水平仪 专业模式 夜景 LUT三色 调色曲线 实况照片 全景定格 影像通道 年月图库 玻璃滑动 来源筛选 涂抹消除 药丸水印 个人方案 双端同框 澄影片尾".split()
if len(argv) > 1:
    sp.run(
        [
            "ffmpeg",
            "-v",
            "error",
            "-y",
            "-i",
            argv[1],
            "-map",
            "0:v:0",
            "-c:v",
            "copy",
            "-an",
            "-map_metadata",
            "-1",
            "-movflags",
            "+faststart",
            root / "picture.mp4",
        ],
        check=True,
    )
tl = s.Timeline(
    name="Dance · 澄影相机 ｜ iOS + Android", global_start_time=ot.opentime.RationalTime(0, 60)
)
v = s.Track(name="01 画面", kind=s.TrackKind.Video)
vo = s.Track(name="02 中文解说", kind=s.TrackKind.Audio)
bgm = s.Track(name="03 配乐及音效", kind=s.TrackKind.Audio)
for i, label in enumerate(labels):
    v.append(clip("picture.mp4", label, i * 240, (i + 1) * 240))
    vo.append(clip("voice.wav", f"{i + 1:02} " + label, i * 240, (i + 1) * 240))
bgm.append(clip("music-bed.wav", "Dance / 120 BPM", 0, 4800))
for track in [v, vo, bgm]:
    tl.tracks.append(track)
ot.adapters.write_to_file(tl, str(root / "Dance.otio"))


def check():
    edit = ot.adapters.read_from_file(str(root / "Dance.otio"))
    assert len(edit.tracks) == 3 and len(edit.tracks[0]) == 20
    for track in edit.tracks:
        assert track.duration().rescaled_to(60).value == 4800
        for part in track:
            assert (root / part.media_reference.target_url).is_file()
    x = [sf.read(root / (f + ".wav"), dtype="float32")[0] for f in ["mix", "voice", "music-bed"]]
    assert len(x[0]) == 48000 * 80 and np.max(np.abs(x[0] - x[1] - x[2])) < 0.0001
    print("OTIO read back, 20 picture clips, 20 voice clips, one score, 4800 frames. Stem sum verified.")


if __name__ == "__main__":
    check()
