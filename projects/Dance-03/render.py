"""Each time sample is stateless. 4800 master frames, seconds are measured in the audio clock."""

from edit import *


def frame(t):
    picture(t)
    if not args.clean:
        subtitles(int(t * 60 + 0.01))
    return G.buf


if __name__ == "__main__":
    import argparse, subprocess, time

    cli = argparse.ArgumentParser()
    cli.add_argument("--width", type=int, default=1080)
    cli.add_argument("--board", nargs="+", type=float)
    cli.add_argument("--clean", action="store_true")
    cli.add_argument("--start", type=int, default=0)
    cli.add_argument("--end", type=int, default=4800)
    cli.add_argument("--step", type=int, default=1)
    cli.add_argument("-o", default="build/Dance.mp4")
    args = cli.parse_args()
    start(args.width)
    t0 = time.time()
    if args.board:
        cols = min(len(args.board), 4)
        board = Image.new("RGB", (cols * G.w, G.h * ceil(len(args.board) / cols)))
        for i, t in enumerate(args.board):
            board.paste(Image.fromarray(frame(t)), (i % cols * G.w, i // cols * G.h))
        board.save(args.o, quality=94)
    else:
        assert 60 % args.step == 0 and args.width % 6 == 0
        cmd = [
            "ffmpeg",
            "-v",
            "error",
            "-y",
            "-f",
            "rawvideo",
            "-pixel_format",
            "rgba",
            "-video_size",
            f"{G.w}x{G.h}",
            "-framerate",
            str(60 // args.step),
            "-i",
            "pipe:0",
            "-ss",
            str(args.start / 60),
            "-t",
            str((args.end - args.start) / 60),
            "-i",
            "build/mix.wav",
            "-map",
            "0:v:0",
            "-map",
            "1:a:0",
            "-c:v",
            "libx264",
            "-threads",
            "3",
            "-preset",
            "veryfast",
            "-crf",
            "17",
            "-pix_fmt",
            "yuv420p",
            "-vf",
            "scale=out_color_matrix=bt709:out_range=tv",
            "-colorspace",
            "bt709",
            "-color_trc",
            "bt709",
            "-color_primaries",
            "bt709",
            "-c:a",
            "aac",
            "-b:a",
            "256k",
            "-ar",
            "48000",
            "-movflags",
            "+faststart",
            "-metadata",
            "title=澄影相机 · iOS & Android | Dance",
            "-metadata",
            "artist=Lucida",
            args.o,
        ]
        p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
        try:
            for i in range(args.start, args.end, args.step):
                p.stdin.write(frame(i / 60))
                if i % 120 == 0:
                    print(i, round(time.time() - t0, 1), flush=True)
        finally:
            p.stdin.close()
            if p.wait():
                raise RuntimeError("ffmpeg failed")
    print("Finished in", round(time.time() - t0, 1), "seconds")
