"""Check every decoded frame, provide timings for the largest anomalies."""

import numpy as np, subprocess as sp, json, sys
from fractions import Fraction
from pathlib import Path


def scan(path, out):
    meta = json.loads(
        sp.check_output(
            [
                "ffprobe",
                "-loglevel",
                "error",
                "-show_entries",
                "stream=codec_name,width,height,start_time,duration,sample_rate,pix_fmt,r_frame_rate,nb_frames,channels",
                "-of",
                "json",
                path,
            ]
        )
    )["streams"]
    fps = Fraction(meta[0]["r_frame_rate"])
    nf = int(meta[0]["nb_frames"])
    x = sp.check_output(
        [
            "ffmpeg",
            "-threads",
            "2",
            "-v",
            "error",
            "-xerror",
            "-i",
            path,
            "-map",
            "0:v:0",
            "-vf",
            "scale=84:112:flags=area,format=gray",
            "-fps_mode",
            "passthrough",
            "-f",
            "rawvideo",
            "-",
        ]
    )
    f = np.frombuffer(x, dtype="uint8").reshape(-1, 84 * 112)
    assert len(f) == nf
    bright = f.mean(1)
    mad = np.abs(np.diff(f.astype("i2"), axis=0)).mean(1)
    impulse = np.minimum(mad[:-1], mad[1:]) - 0.5 * np.abs(f[2:].astype("i2") - f[:-2]).mean(1)

    def top(a):
        return [
            (int(i + 1), round(float(v), 2)) for i, v in sorted(enumerate(a), key=lambda r: -r[1])[:8]
        ]

    times = np.fromstring(
        sp.check_output(
            [
                "ffprobe",
                "-v",
                "error",
                "-select_streams",
                "v:0",
                "-show_entries",
                "packet=pts_time",
                "-of",
                "csv=p=0",
                path,
            ]
        ),
        sep="\n",
    )
    err = abs(np.sort(times) - np.arange(nf) / float(fps)).max()
    result = dict(
        streams=meta,
        frames=nf,
        pts_error_seconds=float(err),
        min_luma=float(min(bright)),
        max_luma=float(max(bright)),
        brightest_changes=top(abs(np.diff(bright))),
        largest_steps=top(mad),
        largest_one_frame_impulses=top(impulse),
        black_frames=int(sum(bright < 3)),
        white_frames=int(sum(bright > 252)),
        fps=float(fps),
    )
    print(json.dumps(result, ensure_ascii=False), flush=True)
    Path(out).write_text(json.dumps(result, indent=2))
    assert err < 0.0001 and min(bright) > 3 and max(bright) < 252


if __name__ == "__main__":
    scan(*sys.argv[1:3])
