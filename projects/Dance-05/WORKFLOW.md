# 光的去向 · 剪辑与重建

[本期发布页](https://github.com/Tiontec/remotion/releases/tag/lucida-promo-02) · [下载全量包](https://github.com/Tiontec/remotion/releases/download/lucida-promo-02/Lucida-02-Complete.zip) · [工程代码](https://github.com/Tiontec/remotion/tree/main/projects/Dance-05)

## 观看和改剪

1. 手机版为 720 × 960，高清版为 1080 × 1440。两版都是 60 fps、60.4 秒，带立体声配乐和 17 条画面字幕。单独下载的 SRT 用于编辑，直接播放时无需再加载。
2. 在支持 OpenTimelineIO 的软件中打开 Lucida-02.otio。让 Lucida-02.mov 与时间线处在同一目录，若需重连，选择该 MOV。全量包内已配置相对路径。MOV 直接重新封装高清 MP4 中的 H.264 与 AAC，保留全部 3,624 帧。
3. 时间线按 12 章分成画面和配乐两轨，可单独调整章节位置和声音。需要修改文字、图层、玻璃或曲线时，进入源码 ZIP 中的 Lucida-02 目录，或全量包的 Source 目录。
4. 按源码 README.md 安装依赖，编辑 film.py、captions.tsv 和 assets。执行 `bash rebuild.sh`，从 build 取回成片。用 `python3 render.py --clean --out clean.mp4` 可导出去掉底部旁白字幕的版本。
5. 快速核对可执行 `WIDTH=540 python3 render.py --start 1352 --end 1364 --out sample.mp4`。发行页独立的 rebuild.sh 只用于查看或放回完整工程目录。

## 素材与验证

本片使用投稿者提供的六张新照片、实况和双摄样片、四段 iOS 屏幕录制。片尾用两端原始截图合成实拍取景。非线性变焦的曲线与屏幕外数字为讲解示意，屏幕内来自实际录制。双摄样片约 30 fps，输出时做时间插值。

配乐取自投稿者提供的《Beauty And A Beat》音频开头 60.4 秒，保留原曲人声，无新增口播。素材及出镜人物的使用授权需单独确认。详见 notes/assets.md。

检查 notes/check.json、notes/check-mobile.json 与 notes/motion.jpg 可复查异常亮度、转场和输出规格。下载独立附件后，在同一目录运行 `sha256sum -c --ignore-missing SHA256SUMS.txt`。全量包解压后可在包内运行 `sha256sum -c FILES.sha256`。
