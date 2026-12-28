# 澄影 APP 宣传视频第一期 · 制作与剪辑

[第一期发布页](https://github.com/Tiontec/remotion/releases/tag/%E6%BE%84%E5%BD%B1APP%E7%9A%84%E5%AE%A3%E4%BC%A0%E8%A7%86%E9%A2%91%E7%AC%AC%E4%B8%80%E6%9C%9F) · [在线浏览源码](https://github.com/Tiontec/remotion/tree/main/projects/Dance-04) · [整包下载](https://github.com/Tiontec/remotion/releases/download/%E6%BE%84%E5%BD%B1APP%E7%9A%84%E5%AE%A3%E4%BC%A0%E8%A7%86%E9%A2%91%E7%AC%AC%E4%B8%80%E6%9C%9F/Lucida-01-Complete.zip)

## 看成片和改剪辑

1. 在手机上下载 Lucida-01-Mobile.mp4。需要高清画质，选择 Lucida-01.mp4。两版均为竖屏 3∶4、60 fps，含中文屏幕旁白和配乐。
2. 解压 Lucida-01-Complete.zip，在支持 OpenTimelineIO 的剪辑软件中打开 Lucida-01.otio。保持 Lucida-01.mov 在同一目录。若软件提示重连媒体，选择该 MOV。单独下载时间线时也需要 MOV。
3. 时间线以第 0 帧起算，把带字幕的成片按 14 章分为画面和声音两轨，可调整顺序、剪短段落或静音。MOV 沿用高清 MP4 的 H.264 画面和 AAC 音频，无二次压缩。
4. 如需修改动画或替换原字幕，进入 Lucida-Promo-01 源码目录。按 README.md 安装依赖，修改 film.py、captions.tsv 或 assets 中的素材。运行 bash rebuild.sh 导出完整成片。使用 python3 render.py --clean --out clean.mp4 生成不含底部字幕的版本，再按需要导入 Lucida.srt。
5. 发行页上的 Lucida-01-Source.zip 可独立解压重建。整包内包含它展开后的全部文件。原始投稿包 APP.zip 在发布页单独保留。

## 制作与验收

- 原照片与截图取自本期 APP.zip。6 张照片已去除位置元数据。iOS 和 Android 截图的黑色取景区填入实拍照片。全景、双摄和实况为示意，不代表真机同步录像。
- 取材自投稿者提供的《Beauty And A Beat》录音片段，以 138 BPM 对齐 4,230 帧。成片保留曲中人声，没有新增口播。公开二次分发前请确认音乐和素材使用权限。
- 在源码目录运行 python3 check.py 成片路径，可检查帧数、时长、声道、异常黑白帧和亮度突变。快门、变焦和转场的视觉效果另行抽帧检查。
- 独立下载的文件可在同一目录运行 sha256sum -c --ignore-missing SHA256SUMS.txt 校验。整包目录内的 FILES.sha256 用于整包解压后的逐文件校验。
