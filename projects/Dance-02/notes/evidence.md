# 录屏、实现与制作依据

## 录屏中的现象

原始素材由项目所有者提供，设备为 iPhone 14 Pro。工程仅保留成片用到的画面序列和测量数据。A、B 分别来自录屏约 17.26 秒、7.805 秒起的片段，C 来自对应成片 15.68 秒处。录屏旋转至横向并裁去两侧黑边。取 60 Hz 时间网格上的源帧，四倍慢放通过重复源帧实现。相机录屏与视频成片的时间轴约差 1.58 秒，对齐有误差。

光流跟踪门框和把手等特征，稳健估计相邻帧间相似变换的尺度。每次动作按起止局部尺度归一化，比较从 10% 到 90% 的耗时。光学切换、手持抖动、防抖、编码和取样都能影响数值。触摸事件没有时间戳，因此不能直接测到手指到屏幕的硬件延时。

- 0.5× 到 3× 的示例取自录屏 17.46 秒附近。主图先绘一条实测曲线，随后按 10% 进度对齐叠加七次不同档位推近的样本。335 ms 是七次推近的中位数，单次示例约 348 ms。
- 录屏 8.005 秒附近，约 117 ms 后转盘读数已至 9×，对应成片约 197 ms 到一半，432 ms 到 90%。成片的缩放进度与界面上的倍率读数使用不同单位。
- `data/flow0.csv` 和 `flow1.csv` 各列依次为时间、帧号、帧间尺度比、水平与垂直位移、内点比例、灰度差。早期分析图表见 `measurements.pdf`。

## 澄影的实现

[Swift 实现](https://github.com/Tiontec/lucida-camera-iOS/blob/fb2b3924218618decf41b5e10cbb4c377da54a04/Rebuild/Sources/ZoomMotion.swift) 与 [Kotlin 实现](https://github.com/Tiontec/lucida-android-phone/blob/3ac5077f5388b23a79ff2bcbbb628388d62cf271/core/domain/src/main/java/com/littlekenzy/lumencam/domain/model/ZoomMotion.kt)

点按优先显示目标档位。零初速、未触发限速时的归一化响应为 `1 − (1 + ωt) exp(−ωt)`，推近取 10，拉远取 12。`data/sim.csv` 保存 Swift 模型运行 `data/PlotZoom.swift` 得到的 60 Hz 输出。0.5× 和 3× 之间的 10% 至 90% 行程分别为 20 帧与 17 帧，约 333 和 283 ms，差 50 ms。

转盘演示给出一条编排的目标倍率轨迹。刻度在对数域平滑跟随，26 ms 是时间常数。画面再根据方向和速度追随刻度，反向时先消除旧速度。热气球和操作界面是动态示意。参数来自澄影的调校，不代表苹果未公开的实现。

`data/main.swift` 和 `Compare.kt` 使用同一组输入，包括点按、拖动、反向和不均匀帧间隔。两个输出文件可用 `python3 data/compare.py` 独立对照。在 24、30、60、90、120 Hz 共 6,884 组模拟采样中，最大绝对差约为 4.44 × 10⁻¹⁵。结果只覆盖数值模型。镜头、系统相机服务和屏幕各有额外耗时。

## 机身参考与美术

依据用户给出的设备型号制作暗紫色标准版 iPhone 14 Pro。参考资料查询于 2026-12-18。
- [苹果规格](https://support.apple.com/en-us/111849)、[发布页与影像](https://www.apple.com/newsroom/2022/09/apple-debuts-iphone-14-pro-and-iphone-14-pro-max/)、[官方尺寸图](https://developer.apple.com/download/files/accessories/dimensional-drawings/iphone-14-pro.pdf)。核对视角与图片地址见 `check.png` 和 `reference-images.txt`。
- 图纸宽 71.45 mm，高 147.46 mm，厚 7.85 mm。后置镜头装饰圈直径 15.61 mm，左侧两个中心沿纵向排列，右侧位于两者中间。机身网格、材质和光学反射由代码生成，正面贴图采用本次提供的澄影截图。倒角、细部、灯光和镜片内部结构为美术近似，省略背部商标。
- [Dance README](https://github.com/vibe-motion/dance/blob/11986f6fd1e746648b86e226799c5c121062b3d6/README.md) 和 [SKILL.md](https://github.com/vibe-motion/dance/blob/11986f6fd1e746648b86e226799c5c121062b3d6/SKILL.md) 用于节拍分析和分镜设计。配乐使用本次随素材提供的《Letting Go + 溯》，保留原速，解码约 31.4166 秒。演示参考片只用来研究动效，没有混入它的音乐或视频。公开发布前请确认配乐和现场录屏的使用范围。
- 中文字体为 Noto Sans CJK SC，拉丁字母使用 Inter Tight 和 DejaVu Sans Mono。字体许可随附在 assets/fonts。图标及相机界面来自本次上传的原始素材。
