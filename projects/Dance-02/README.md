# 澄影 · 丝滑变焦 ｜ Letting Go + 溯

3∶4 竖屏，1080 × 1440，60 fps，共 1,885 帧，约 31.42 秒。音乐版和普通话讲解版共用画面。音乐版保留原速配乐，加上刻度声和转场声。讲解版在旁白出现时压低配乐，并附可关闭的简体中文字幕。

## 直接剪辑

先完整解压，再用支持 OpenTimelineIO 的剪辑软件打开 `build/Dance-Music.otio` 或 `build/Dance-Mandarin.otio`。两条时间线都按 11 个镜头分段，引用同目录的 `picture.mp4`。若需要手动重新关联，请选择 `build` 目录。也可以在剪映中将以下素材的开头全部对齐零秒。

|版本|共同画面|要叠加的声音|
|---|---|---|
|音乐版|picture.mp4|score.wav 原速配乐、ticks.wav 音效|
|讲解版|picture.mp4|voice.wav 旁白、music.wav 已自动降低音量的配乐、foley.wav 音效|

`build/Dance.srt` 是讲解版字幕。图表、标题和镜头标识已渲染到视频轨里。要逐层修改文字、速度、镜头、材质和动效，请用下方源码。两版的分轨增益不同，请按表搭配。

## 修改画面和声音

|目标|位置|
|---|---|
|看每个音乐落点和镜头交接|[分镜和卡点表](notes/cues.md)、[动效设计](notes/motion.md)、`data/cues.json`|
|修改节拍、镜头和片尾|入口 `sequence.py`，时间以 60 fps 帧号表示，从 0 开始|
|更换产品图或相机截图|原始 `assets/icon.jpg`、`assets/screen.png`，轮廓和分层在 `plates.py`，三维手机在 `device.py`|
|修改录屏、标题、进度曲线|镜头在 `shots.py`，配色、文字和动画基元在 `art.py`|
|修改热气球场景或手势|插画和对数刻度在 `valley.py`，双层跟随模型在 `motion.py`|
|修改镜筒和粒子|镜筒轨迹与曝光在 `optics.py`，采样粒子在 `dots.py`|
|修改普通话解说|句库 `data/lines.txt`，选用的句子编号、起始帧及结束帧见 `data/dialog.json`，对应录音 `assets/vo/01.wav` 到 `16.wav`。替换录音后再运行 `mix.py`|
|重新测量或核对|[数据依据和限制](notes/evidence.md)、[测量图](notes/measurements.pdf)、`data/compare.py`。图表文案与数值需要一起更新|

这版片尾以 1179 × 2556 对应截图纹理，以 1197 × 1210 对应图标的镜心、外缘和闪光灯。更换布局时要同步校准贴图尺寸、控件取样坐标与遮罩。素材保持原样，遮罩在渲染时应用。工程不需要导入参考视频。

## 从源码重建

以下命令从本文件所在目录运行。推荐 Linux、Python 3.12、支持 H.264 编码的 FFmpeg 7 和 ffprobe、OpenGL 3.3 或以上。无显卡的 Linux 可用 Mesa EGL 软件渲染。重建会更新 build 下的同名文件，请先保存自己的修改。

```bash
python3 -m venv .venv
source .venv/bin/activate
python3 -m pip install -r requirements.txt
python3 data/compare.py
python3 mix.py
python3 tools/test_timing.py
python3 render.py --width 270 --board 40 167 430 650 789 991 1144 1300 1538 1619 1665 1820 -o build/board.png
python3 render.py
python3 tools/finish.py build/Dance-Music.mp4
python3 tools/validate.py build/Dance-Music.mp4 --out build/checks/music
python3 tools/validate.py build/Dance-Mandarin.mp4 --out build/checks/mandarin
```

默认输出 `build/Dance-Music.mp4`。打包脚本复用同一条视频流，生成 `Dance-Mandarin.mp4`、`Dance-Music.mov`、无声画面与两条 OTIO 时间线。音乐版 MOV 保留 48 kHz、16 位 PCM 立体声。校验脚本核对帧数、时间戳、编解码、音频对齐、峰值和接缝。包内按需重建的混音总轨为 `mix.wav`、`narrated.wav`，不要把总轨与分轨同时播放。

快速检查片尾可运行 `python3 render.py --start 1579 --end 1885 --width 540 --step 2 -o build/ending.mp4`。给 render.py 加 `--captions` 可单独渲染带硬字幕的画面，默认音乐版无需加字幕。

## 进阶

- 想替换音乐，可以使用 `python3 tools/cues.py assets/music.m4a --fps 60 -o data/cues.json` 重新分析。还要按实际听感更新时长、sequence.py、mix.py、台词、OTIO 分段和校验脚本。
- 已含全部旁白源录音。原旁白使用 [Kokoro 中文模型](https://huggingface.co/hexgrad/Kokoro-82M-v1.1-zh) 的 99 号音色。若想重新合成，可另装 sherpa-onnx 并下载[对应模型](https://github.com/k2-fsa/sherpa-onnx/releases/download/tts-models/kokoro-int8-multi-lang-v1_1.tar.bz2)，再运行 `python3 tools/voice.py /path/to/kokoro-int8-multi-lang-v1_1 2 3`。例子只替换第 2 和第 3 句，也可直接放入自己的 WAV。
- 对外发布前请确认配乐、实际录屏与品牌素材的使用权。字体许可见 `assets/fonts`。本次的参考片、圈注截图和账户资料均未作为成片素材。
