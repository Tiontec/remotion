# 澄影相机 · 光的去向

第二支竖屏产品片。画面以暖白纸、钴蓝印刷字、移动相框和取景圆环串联。全片 60.4 秒，1080 × 1440，3∶4，60 fps，3,624 帧，H.264 和 AAC 立体声。章节与中文字幕均有可编辑文件。

## 从源码导出

工程以 Python 编排动画，C++17 栅格化画面，FFmpeg 读取实拍素材、编码与封装。工程内含字体及许可、已定向的照片、剪辑用视频、背景音乐选段。解压后无需联网拉取素材。

Linux 环境提供 Python 3.10 或以上、C++17 编译器、FFmpeg 和 FFprobe。FFmpeg 应含 libx264 与 AAC 编码器。制作环境使用 Python 3.12、Pillow 13 和 NumPy 2.3。首次执行自动生成本机 pixels.so。

```bash
python3 -m venv .venv
source .venv/bin/activate
python3 -m pip install -r requirements.txt
bash rebuild.sh
```

在 build/ 目录取回高清版、手机播放版、封面、分镜和字幕。通过 WIDTH=540 bash rebuild.sh 也可做低分辨率试算，手机版始终会被缩放到 720 × 960。

## 改一个镜头

1. 查 notes/chapters.txt 的章节时间或 notes/beats.csv 的拍号。时间零点按音频首个解码样本计算。拍号 0 为 1.330 秒，此后每拍 10/23 秒。每一帧按最近的显示时间落点。
2. 改 film.py 里的 deck、camera、transport、spread、gallery、ending。各段共用同一条时间轴，参数 t 表示拍号。连续位置由 rise 计算，曲线两端的速度、加速度归零。双摄和实况的画面来自视频文件。曲线、标注、玻璃边缘、移动相框为独立图层，写入照片的特效不在此工程内拆分。
3. 改 captions.tsv 的起拍、止拍和文字，三个字段用制表符分隔。render.py 同步生成 Lucida.srt。成片已有内嵌画面字幕，播放器无需再加载 SRT。
4. 修改 assets 下的剪辑媒体时保留文件名、画幅和帧率，或者同步调整 film.py。footage.py 会读取视频尺寸、帧率等元数据。录屏采用 CFR，原音未混入。若修改音乐，替换 track.flac 后检查长度、起拍和 BPM，同时修改 studio.py、film.py 与 timeline.py。
5. 替换散落照片时可在 film.py 的文件名后指定预滤波宽度，例如 P08@1500。屏幕内的素材走独立图层，无需重新生成图标。
6. 最后运行 rebuild.sh。notes/check.json 和 notes/check-mobile.json 给出两种导出版本的检验结果。notes/motion.jpg 是重点转场相邻九帧的亮度缩图。导出与 CPU、库版本、色彩管理有关，不同设备不保证文件字节相同。

### 局部预览

```bash
WIDTH=540 python3 render.py --start 1320 --end 1620 --out pano-proof.mp4
python3 render.py --poster 2.90 --out cover.jpg
python3 render.py --clean --out no-narrative-text.mp4
```

帧区间使用左闭右开。--clean 去除底部旁白字幕，保留功能标题及实录界面中的文字。notes/assets.md 含镜头来源和取舍。请在对外发布前确认音乐、照片和出镜人物的使用授权，工程所含音乐沿用委托方提供的音源，未附带额外商业使用授权。
