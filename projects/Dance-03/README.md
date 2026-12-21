# 澄影相机 · Dance

澄影 iOS 与 Android 产品介绍。画面为 1080 × 1440，3∶4 竖屏，60 fps，共 4,800 帧。声音为 48 kHz 双声道，80 秒。原创电子配乐，120 BPM，20 句普通话解说。

[第 03 期发布页](https://github.com/Tiontec/remotion/releases/tag/dance-v3.0.0) · [中文讲解 MP4](https://github.com/Tiontec/remotion/releases/download/dance-v3.0.0/Lucida-Dance.mp4) · [无旁白 MP4](https://github.com/Tiontec/remotion/releases/download/dance-v3.0.0/Lucida-Music.mp4) · [完整剪辑工程](https://github.com/Tiontec/remotion/releases/download/dance-v3.0.0/Lucida-Dance-Source.zip) · [重建与归档](WORKFLOW.md)

在 GitHub 浏览的源码目录中，已渲染的视频和分轨存放于 **Releases → Assets**。下载完整工程可直接剪辑。从 Git 获取源码时，请先按下方重建步骤生成 build 目录。

## 直接剪辑

1. 解压完整目录，打开 build/Dance.otio。支持 OpenTimelineIO 的剪辑软件可以读取切好的画面、分句解说和配乐三条轨道。如果提示媒体离线，请定位到同一目录的 picture.mp4、voice.wav 和 music-bed.wav。
2. 使用其他软件时，把 picture.mp4、voice.wav 和 music-bed.wav 的起点全部放在零秒。后两条以原始音量叠加，可还原成片音频。mix.wav 是已合成的完整声音，单独使用即可。
3. 如果只需要音乐，使用 music.wav。它包含快门、拨动声和过渡音效，没有说话时的音量衰减。narration.wav 是整段单声道干声。voice 文件夹保留每一句的原始配音。
4. picture.mp4 是无声全分辨率画面，带功能标题和讲解字幕。换字幕时，先按下文生成无讲解字幕的新画面，再导入 build/Dance.srt，避免重叠。图标、交互、文案和三维效果在 Python 源码里逐帧生成。OTIO 负责剪辑，标题和控件可在源码中改动。

## 在根目录重建

已用 Linux x86_64、Python 3.12、FFmpeg 7.1、Mesa EGL 测试。需要可用的 OpenGL 3.3，FFmpeg 含 libx264 编码器，ffprobe 位于 PATH。Debian 可安装 ffmpeg、libegl1、libegl-mesa0、libgl1-mesa-dri 和 libfontconfig1。虚拟机可用 Mesa 软件渲染。其他系统的 OpenGL、字体光栅化或编码器可能带来细微差别。画面和声音素材均在本包，装好依赖即可离线运行。建议保留原包，另复制一份用于改动。

~~~bash
python3 -m venv .venv
. .venv/bin/activate
python3 -m pip install -r requirements.txt
python3 score.py
python3 mix.py
python3 render.py --width 360 --step 4 -o build/preview.mp4
python3 render.py -o build/Dance.mp4
python3 timeline.py build/Dance.mp4
python3 check.py build/Dance.mp4 notes/master.json
~~~

score.py 会按固定随机种子重建音乐。已有 build/music.wav 时可以跳过。mix.py 会重新写入字幕、时序、混音及分轨。render.py 默认输出完整讲解版，timeline.py 会用提供的成片更新静音画面和时间线。成片制作时分两段按相同时间轴渲染，在第 2340 帧接合，只编码一次完整音轨。全片单次重建可得到相同时间和动作，编码字节可能有差别。

### 常用命令

~~~bash
# 单张封面与组合分镜。数字单位是秒
python3 render.py --clean --board 73.7 -o build/cover.jpg
python3 render.py --width 270 --board 2 10 21 30 34 38 46 54 61 66 73 78 -o build/examples.jpg

# 仅检查玻璃手势，起止参数为帧，末帧不包含
python3 render.py --start 3120 --end 3360 --width 540 -o build/glass.mp4

# 移除下方讲解字幕，保留产品标题。第二条命令可提取静音画面
python3 render.py --clean -o build/no-captions.mp4
ffmpeg -i build/no-captions.mp4 -map 0:v:0 -c:v copy -an build/clean-picture.mp4

# 保留字幕和功能标题，只换成完整音乐
ffmpeg -i build/picture.mp4 -i build/music.wav -map 0:v:0 -map 1:a:0 -c:v copy -c:a aac -b:a 256k -movflags +faststart build/music-only.mp4
~~~

## 编辑地图

|需要改的内容|文件与方法|
|---|---|
|镜头顺序、遮罩、衔接时间|edit.py 的 picture 与 transition，单位为秒|
|相机造型、镜头材质、反射|device.py 中的网格、顶点及片元着色器|
|开头、倍率、转盘与校平|capture.py、valley.py 和 notes/sim.csv|
|专业模式、夜景、LUT、曲线与实况|light.py、studio.py 的 photo 以及 valley.py|
|全景、空间路径与转场快门|space.py 的 pano、tube 和 fly|
|年月图库、滑块、筛选、消除、水印、方案|gallery.py|
|片尾、双机、粒子和标志|final.py、studio.py|
|配色、字幕样式、画幅、渲染参数|art.py、studio.py、render.py|
|配乐、音效、旁白与字幕|score.py、text.txt、voice、mix.py|
|时间线和检查|timeline.py、check.py、notes 文件夹|

解说文字为 text.txt 的 20 行，每行占 4 秒。建议录成 3 至 3.5 秒的单声道 WAV，替换对应 voice/01.wav 至 voice/20.wav，运行 mix.py 后重新渲染。文字太长会超过安全宽度，请同步缩短或在 studio.py 调整字号。要重新合成某一句，可额外安装 sherpa-onnx 2.0.4，下载 notes/references.md 所列模型并解压，然后运行以下命令。原始配音已附带，通常无需模型。

~~~bash
python3 speak.py /path/to/kokoro-int8-multi-lang-v1_1 3 4
python3 mix.py
~~~

[分镜与节拍](notes/cues.md) · [产品与素材出处](notes/references.md) · [取样总览](notes/board.jpg) · [接缝叠帧](notes/seams.jpg) · [逐帧检查](notes/master.json)
