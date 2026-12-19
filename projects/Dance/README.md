# Dance ｜ 澄影 · 丝滑变焦

本工程生成 41.70 秒的中文竖屏讲解，3∶4，1080 × 1440，60 fps，共 2,502 帧。片头用 iPhone 14 Pro 录屏说明点按和转盘，后半用澄影算法驱动热气球取景示例。工程采用 Python、Skia 和 OpenGL。

**[下载完整剪辑工程](https://github.com/Tiontec/remotion/releases/download/dance-v1.0.0/Dance-source.zip)**　·　[制作说明](WORKFLOW.md)

Git 仓库收录可重建的源文件和素材。下文的 `build/` 媒体随 Release 完整工程包交付，也可从仓库安装依赖和 `opentimelineio==0.18.1` 后执行 `bash tools/build.sh` 生成。用 `python3 tools/package.py` 打包。重建或混音时请在副本里操作。

## 先选你要改的部分

- **剪辑和声音**　导入 `build/Dance.otio` 到支持 OpenTimelineIO 的软件。画面分 10 段，旁白、音乐、音效各一轨。若软件提示重新关联，在同一目录选择 `picture.mp4` 和三个 WAV 文件。视频轨包含成片字幕。单独剪辑也可将 `picture.mp4` 和 `voice.wav`、`music.wav`、`foley.wav` 对齐到零点。混音总轨 `mix.wav` 只用于试听或直接替换，不要重复叠加。
- **替换旁白**　编辑 `data/lines.txt` 每行的起始帧、结束帧和文字，替换同序号的 `assets/vo/01.wav` 至 `16.wav`。用 `python3 mix.py` 重新生成配音、SRT、字幕数据和混音。原素材按普通话合成，录自己的声音也可以。
- **修改画面**　`art.py` 管颜色和字型，`shots.py` 管文案、转场、录屏、曲线和两个模拟镜头，`device.py` 管机身网格、镜头和着色器，`optics.py` 管镜筒穿行，`valley.py` 管热气球、山湖和变焦盘，`dots.py` 管粒子和片尾。
- **调整变焦**　`motion.py` 读取缩放采样，脚本中的 `dial_table` 可改目标轨迹、刻度跟随常数和镜头阻尼。片中毫秒值为这次实测结论，替换模型后需要同步修改文案。
- **查节奏和依据**　`notes/cues.md` 是分镜表，`data/cues.json` 保存音乐攻击点，`notes/measurements.pdf` 收录两页测量图，`notes/evidence.md` 解释边界和出处。`build/checks` 保存成片校验数据、分镜接缝和缩略图。

## 从源码重建

在工程根目录运行。测试环境为 Linux x86_64、Python 3.12、FFmpeg 7.1、Mesa EGL 软件渲染。需要 FFmpeg 和 FFprobe 在 PATH 中。无独显时可以用 Mesa llvmpipe，Debian 系统对应软件包包括 ffmpeg、libegl1、libegl-mesa0、libgl1-mesa-dri 和 libfontconfig1。其他桌面系统需提供可用的 OpenGL 3.3 上下文，实际输出可能有轻微差异。已有素材和音频均在包内，装好依赖后可以离线渲染。

```bash
python3 -m venv .venv
. .venv/bin/activate
python3 -m pip install -r requirements.txt
python3 data/compare.py
python3 mix.py
python3 render.py --width 432 --step 3 -o build/preview.mp4
python3 render.py -o build/Dance.mp4
python3 tools/validate.py build/Dance.mp4
```

### 常用导出

```bash
# 取关键帧作对照
python3 render.py --width 360 --board 45 275 746 1547 1793 2175 2423 -o build/board.png
# 预览一小段，帧范围左闭右开
python3 render.py --width 540 --start 1422 --end 1655 -o build/tunnel.mp4
# 只关掉旁白字幕，保留动画本身的标题、数字、曲线和音频
python3 render.py --no-captions -o build/no-captions.mp4
# QuickTime 容器。画面直接复用，音频改为未压缩立体声
ffmpeg -y -i build/Dance.mp4 -i build/mix.wav -map 0:v:0 -map 1:a:0 -map_metadata -1 -c:v copy -c:a pcm_s16le -movflags +faststart build/Dance.mov
# 根据新成片重建剪辑工程。给此命令传入无字幕成片即可用外置 SRT
python3 -m pip install opentimelineio==0.18.1
python3 tools/timeline.py build/Dance.mp4
```

`build/Dance.srt` 单独提供，给无字幕画面使用。原片已带字幕。OTIO 时间线提供分段成片和独立音轨，三维几何、图形、粒子和文字的逐层编辑使用 Python 文件。截取短片和编辑后先检查 `build` 输出，避免覆盖自己的改动。

### 可选的重新配音

原声使用 [Kokoro v1.1 中文模型](https://huggingface.co/hexgrad/Kokoro-82M-v1.1-zh) 和 sherpa-onnx，音色编号 99。包内含全部配音 WAV。只有要重新合成才需另行下载 [模型压缩包](https://github.com/k2-fsa/sherpa-onnx/releases/download/tts-models/kokoro-int8-multi-lang-v1_1.tar.bz2) 并解压。

```bash
python3 -m pip install sherpa-onnx==2.0.4
python3 tools/voice.py /path/to/kokoro-int8-multi-lang-v1_1 2 3
python3 mix.py
```

上例只替换第 2、3 句。省略序号会重新配全部 16 句。注意先备份原声。若将来公开分发，请确认原实拍片段可公开，并核对音乐、字体和素材的署名及授权。
