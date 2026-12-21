# 第 03 期 · 澄影双端产品介绍

[当期发布页](https://github.com/Tiontec/remotion/releases/tag/dance-v3.0.0) · [完整剪辑工程](https://github.com/Tiontec/remotion/releases/download/dance-v3.0.0/Lucida-Dance-Source.zip) · [分镜与时间点](https://github.com/Tiontec/remotion/tree/dance-v3.0.0/projects/Dance-03/notes/cues.md)

## 选取工程

- 下载完整工程后，进入 Lucida-Dance，直接导入 build/Dance.otio。原始分轨和渲染画面均保留。时间线包含 20 个画面片段、20 个解说片段、一条配乐。
- 从 Git 仓库重新生成时，进入 projects/Dance-03，再按 README 安装系统和 Python 依赖。保留照片、字体、许可说明、语音片段与 notes。
- 如需修改功能演示，先看 notes/references.md。照片、机身和简化交互仅作示意。按 notes/cues.md 把关键动作和转场落在原时轴上。

## 在电脑上重建

在工程目录运行 `bash rebuild.sh`。脚本从 score.py 生成 120 BPM 原创配乐，在 mix.py 合成旁白、声音分轨和 SRT，渲染一次画面，再分别封装两款 MP4 和一款 PCM 音频的 MOV。最后生成剪辑时间线，检查画面时间戳，核对三份视频轨是否一致。输出保存在 build 中。

仅重新生成时间线时，在已有音轨的前提下运行 `python3 timeline.py build/Lucida-Dance.mp4`。如果只有轻量源码，先运行 `python3 score.py` 和 `python3 mix.py`，再将命令中的视频路径换为下载的讲解版 MP4。

## 检查与归档

1. 解说版和配乐版都长 80 秒，共 4,800 帧。检查正片、画面转场和音轨峰值，重点关注变焦、快门、空间飞行进入图库和玻璃归位。
2. 新建一个空目录解压完整工程，回读 build/Dance.otio。媒体引用应为相对路径，voice.wav 与 music-bed.wav 原音量相加应还原 mix.wav。
3. 对外分享前，核对画面、授权、字幕、音频、压缩包文件列表及元数据。保留 Git 源码和手动下载的完整工程。上线后在 Releases 的 Assets 校验文件摘要。
4. 需要改剪时保留第 03 期原始资产。为新作品单独建目录、标签和发布页，再更新仓库首页索引。
