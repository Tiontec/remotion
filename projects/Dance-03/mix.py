"""Mix and duck generated or hand-recorded speech, make a frame-accurate caption list."""

import numpy as np, soundfile as sf, scipy.signal as signal, subprocess as sp, json
from pathlib import Path

S = 48000
m, s = sf.read("build/music.wav", dtype="float32")
assert s == S
voice = np.zeros(len(m), "f")
gain = np.ones_like(voice)
events = []


def stamp(f):
    ms = round(f * 1000 / 60)
    return f"00:{ms // 60000:02}:{(ms // 1000) % 60:02},{ms % 1000:03}"


srt = ""
for i, text in enumerate(Path("text.txt").read_text().splitlines()):
    path = "voice/%02d.wav" % (i + 1)
    duration = sf.info(path).duration
    tempo = max(1, min(1.6, duration / 3.53))
    v = np.frombuffer(
        sp.check_output(
            [
                "ffmpeg",
                "-loglevel",
                "error",
                "-i",
                path,
                "-af",
                f"atempo={tempo:.6f},highpass=f=84,lowpass=f=10800",
                "-ar",
                str(S),
                "-ac",
                "1",
                "-f",
                "f32le",
                "-",
            ]
        ),
        "<f4",
    )
    v = v[: round(3.65 * S)]
    v = np.tanh(0.192 * v / np.sqrt(np.mean(v * v)))
    v *= np.interp(np.arange(len(v)), [0, 600, len(v) - 1050, len(v)], [0, 1, 1, 0])
    start = i * 240 + (24 if i in [0, 19] else 12)
    j = start * 800
    l = j + len(v)
    voice[j:l] = v
    a = max(0, j - 9000)
    b = min(len(gain), l + 16000)
    gain[a:b] = np.minimum(gain[a:b], np.interp(np.arange(a, b), [a, j, l, b], [1, 0.43, 0.43, 1]))
    end = min(i * 240 + 238, start + round(len(v) / 800) + 6)
    events.append([start, end, text.rstrip("。")])
    srt += f"{i + 1}\n{stamp(start)} --> {stamp(end)}\n{text}\n\n"
Path("build/Dance.srt").write_text(srt)
Path("notes/captions.json").write_text(json.dumps(events, ensure_ascii=False, indent=2))
sf.write("build/narration.wav", voice, S)
sf.write("build/mix.wav", 0.94 * np.tanh((m * gain[:, None] * 0.68 + voice[:, None] * 1.08) * 1.12), S)
# Stereo stems. Remove only the instrumental contribution for the dialogue stem.
# The two printed stems sum to the 16-bit reference mix within one PCM step.
backing = 0.94 * np.tanh(m * gain[:, None] * 0.68 * 1.12)
total, _ = sf.read("build/mix.wav", dtype="float32")
sf.write("build/music-bed.wav", backing, S)
sf.write("build/voice.wav", total - backing, S)
