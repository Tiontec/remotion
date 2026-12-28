# 澄影相机 · 双端宣传片第一期

![双端封面](notes/Cover.jpg)

这支 70.5 秒的 3∶4 竖屏短片从树下的一束阳光出发，在相册里找到 16 秒后拍下的第二张照片。成片带音乐与 20 段中文屏幕旁白，没有添加解说音轨。画面为 1080 × 1440、60 fps、Rec.709，音频为双声道 AAC。片尾署名为雾峥奕，项目地址为 [github.com/Tiontec](https://github.com/Tiontec)。

## 从哪里开始改

|文件|作用|
|---|---|
|[notes/story.md](notes/story.md)|14 个章节与起始帧。|
|[captions.tsv](captions.tsv)|三列分别是开始拍、结束拍、字幕正文。用真正的 Tab 分隔。|
|[Lucida.srt](Lucida.srt)|供剪辑软件导入的字幕。成片已经压入字幕，避免重复叠加。|
|[film.py](film.py)|主创作文件。每个场景是一个函数，形参 t 以拍为单位。每行图像调用都可改位置、比例、旋转、透明度和内容。|
|[studio.py](studio.py)|照片加载、真机界面合成、字体、颜色和绘图函数。|
|[pixels.cpp](pixels.cpp)|双线性纹理采样、球面映射、圆角形状、折射和边缘高光。|
|[render.py](render.py)|画面尺寸、主时间线、章节间交叠、导出和单帧预览。|
|[timeline.py](timeline.py)|生成时间表、节拍表、SRT 及 MP4 章节，用原画质重新封装音轨。|
|[cover.py](cover.py)|双端宣传封面。|
|[storyboard.py](storyboard.py)|从成片提取 16 个镜头，生成 [分镜总览](notes/Storyboard.jpg)。|
|[check.py](check.py)|检查音视频轨、帧数和突变候选。|
|[notes/beats.csv](notes/beats.csv)|从第 0 拍到第 160 拍对应的秒数和帧号。|

制作工具沿用仓库的 Python 与 FFmpeg 工作方式，新加了可编辑的 C++ 光学绘制模块。完整工程含本片实际使用的全部图像、音乐段落和字体。可离线重绘，无需相机、模拟器或在线素材服务。

## 重新输出

使用 Python 3.11 或更新版本、C++17 编译器和支持 libx264、AAC、ffprobe 的 FFmpeg。已在 Linux 上运行。第一次执行时会在工程目录编译 pixels.so。所用 Python 依赖为 NumPy 与 Pillow。

```bash
python3 -m venv .venv
source .venv/bin/activate
python3 -m pip install -r requirements.txt
bash rebuild.sh
```

完整输出为 Lucida-01.mp4。picture.mp4 是保留的无声画面中间文件。按默认设置导出时，音量已在 track.flac 中调整，不必再次增益。

```bash
# 在第 10 秒打印一张不含底部字幕的画面
python3 render.py --poster 10 --out zoom.jpg

# 只检查变焦一段，快速预览用 540 × 720
WIDTH=540 python3 render.py --start 417 --end 835 --out test.mp4

# 无底部字幕版，保留片中的设计文字、实拍与演示标记
python3 render.py --clean --silent --out clean.mp4
python3 timeline.py --master clean.mp4 --out clean-with-music.mp4

# 只换音乐或调整章节，无需重绘画面
python3 timeline.py --master picture.mp4 --out revised.mp4

# 生成封面和适合手机传输的小文件版
python3 cover.py
python3 storyboard.py Lucida-01.mp4
bash mobile.sh Lucida-01.mp4 Lucida-01-Mobile.mp4
```

渲染时间线采用每拍 60/138 秒，每帧直接由当前时间计算，避免使用整数帧累加导致的音乐漂移。替换配乐时，请同步调整 studio.py 中的 BPM、render.py 中的总帧数、各镜头拍点和字幕。check.py 中 4230 帧是这一版的验收基准。

## 取材与演示边界

- 原始材料为 [Tiontec/remotion](https://github.com/Tiontec/remotion) 的「澄影APP的宣传视频第一期」发行资产 APP.zip。其 SHA-256 为 `d4d18ae82aeeb4ae67532abf89fcf6af2418bdc1467c11b20faf915c4a82ccf8`。素材编号对应关系见 [notes/assets.md](notes/assets.md)。
- Android、iOS 真机界面来自原始 PNG。黑色取景区填入了用户提供的照片。产品示意层由代码绘制。全景球面使用湖景照片贴图，双摄使用两幅独立照片，实况用静帧演示时间轴。这几处没有真实拍摄过程录像，不宜当作机型实测样片。
- 字幕沿用原项目的短句讲述方式，按本次素材与功能重写。音乐只使用用户提供的原始录音选段，保留歌曲本身的人声。公开分发前请确认音乐及素材使用权限。参考片只用于研究节奏和衔接，没有收入成片或此工程。
- 非线性变焦参考 [iOS 变焦实现](https://github.com/Tiontec/lucida-camera-iOS/blob/main/Rebuild/Sources/ZoomMotion.swift)。双摄、全景和专业模式的实际能力由系统、硬件与应用版本决定。
- 片尾仅展示作者公开名称和 GitHub 主页。应用仓库为 [iOS](https://github.com/Tiontec/lucida-camera-iOS) 与 [Android](https://github.com/Tiontec/lucida-android-phone)。
