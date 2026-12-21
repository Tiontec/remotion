"""Optional voice generation with Kokoro v1.1 zh through sherpa-onnx. Run from project root."""

import sys
from pathlib import Path
import sherpa_onnx as so
import numpy as np
import wave

root = Path(sys.argv[1])
k = so.OfflineTtsKokoroModelConfig(
    model=str(root / "model.int8.onnx"),
    tokens=str(root / "tokens.txt"),
    voices=str(root / "voices.bin"),
    data_dir=str(root / "espeak-ng-data"),
    lexicon=str(root / "lexicon-zh.txt"),
    dict_dir=str(root / "dict"),
)
tts = so.OfflineTts(so.OfflineTtsConfig(model=so.OfflineTtsModelConfig(kokoro=k, num_threads=2)))
for i, line in enumerate(Path("text.txt").read_text().splitlines(), 1):
    s = line.replace("澄影", "成影")
    if len(sys.argv) > 2 and str(i) not in sys.argv[2:]:
        continue
    x = tts.generate(s, sid=99, speed=1.055)
    data = np.asarray(x.samples)
    active = np.where(abs(data) > abs(data).max() * 0.006)[0]
    data = data[max(active[0] - 1000, 0) : active[-1] + 2000]
    print(i, s, round(len(data) / x.sample_rate, 2), flush=True)
    with wave.open(f"voice/{i:02}.wav", "wb") as w:
        w.setparams((1, 2, x.sample_rate, len(data), "NONE", "NONE"))
        w.writeframes((data * 28500 / max(abs(data))).astype("<i2").tobytes())
