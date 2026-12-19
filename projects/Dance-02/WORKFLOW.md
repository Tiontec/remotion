# 澄影 · 丝滑变焦 第二剪

## 开始

通读 README、notes/cues.md、notes/motion.md 和 notes/evidence.md。保留上一期目录。第二剪使用《Letting Go + 溯》原速，音乐、声音设计、解说与字幕共享从零开始的 1,885 帧时间轴。用户提供的图标和相机截图在合成时按轮廓取样，保留原始分辨率。

## 生成和复查

在项目目录准备 Python 3.12、Mesa EGL、FFmpeg 和 ffprobe，再按以下顺序运行。仓库也提供手动工作流 Render Dance 02。

```bash
python3 -m pip install -r requirements.txt
bash tools/build.sh
python3 tools/package.py
(cd build/release && sha256sum -c SHA256SUMS.txt)
```

先检查双端采样、时间轴和分轨，完成主画面后生成两份 MP4、音乐版 MOV、可选字幕和两套 OTIO。检查 build/checks 的音频偏移、峰值、转场和片尾。解压工程，检查两条时间线的相对路径以及代表帧重绘。对外发布前核对素材使用范围、元数据、文件清单和敏感信息。

## 归档

将成片、完整剪辑工程、可重建源码、字幕、声音分轨、分镜、封面、说明、手动工作流和校验清单放进同一份 GitHub Release。全量包包含三份成片和完整工程，另附工作流等资料。分轨已在工程内，源码轻量包供无需预渲染画面的用户单独下载。保留旧标签和原有下载链接。在草稿核对每个远端文件的长度与 SHA-256 后再公开、标记最新并复验下载。GitHub 自动生成的源代码包只含 Git 跟踪的文件。
