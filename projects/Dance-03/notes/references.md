# 制作资料与边界

## 产品

- [澄影 iOS 6.7.6](https://github.com/Tiontec/lucida-camera-iOS/tree/v6.7.6) 和 [Android 4.1.4](https://github.com/Tiontec/lucida-android-phone/tree/v4.1.4) 的相机、全景、图库、编辑和设置。图标沿用澄影项目素材。
- 开场沿用上一支变焦讲解里制作的 iPhone 14 Pro 机身模型，按 [Apple 规格](https://support.apple.com/en-us/111849)、[产品图](https://www.apple.com/newsroom/2022/09/apple-debuts-iphone-14-pro-and-iphone-14-pro-max/) 和 [尺寸图](https://developer.apple.com/download/files/accessories/dimensional-drawings/iphone-14-pro.pdf) 参考建模。机身 71.45 × 147.46 × 7.85 毫米，镜片内部、倒角、材质和反光为美术近似。片尾两部手机是示意图，安卓为通用打孔屏。
- 变焦参考 [ZoomMotion.swift](https://github.com/Tiontec/lucida-camera-iOS/blob/fb2b3924218618decf41b5e10cbb4c377da54a04/Rebuild/Sources/ZoomMotion.swift) 和 [ZoomMotion.kt](https://github.com/Tiontec/lucida-android-phone/blob/3ac5077f5388b23a79ff2bcbbb628388d62cf271/core/domain/src/main/java/com/littlekenzy/lumencam/domain/model/ZoomMotion.kt)。notes/sim.csv 来自前作的 Swift 60 Hz 运行结果，列依次为起始倍率、时间、相机倍率。本片取 0.5× 至 3× 的归一化进度来表现 1× 至 3×，转盘回拉是编排的对数运动。
- 这些是产品功能的动态讲解。照片仅作构图示范，界面简化重绘。滤镜、夜景、全景、消除和水印参数是动画模拟，无法用来评价真机成像。项目功能依赖具体系统、镜头和机型。导出的是个人方案，未声称双端 JSON 格式完全兼容。

## 制作

- [Dance README](https://github.com/vibe-motion/dance/blob/11986f6fd1e746648b86e226799c5c121062b3d6/README.md) 与 [SKILL.md](https://github.com/vibe-motion/dance/blob/11986f6fd1e746648b86e226799c5c121062b3d6/SKILL.md) 用于编曲时序、视觉设计、接缝检查。未使用仓库默认音乐。
- 音乐和音效均由 score.py 合成。普通话旁白使用 [Kokoro](https://huggingface.co/hexgrad/Kokoro-82M) 的多语种模型，通过 sherpa-onnx 本地生成。已附独立配音。可选重新合成模型为 [kokoro-int8-multi-lang-v1_1](https://github.com/k2-fsa/sherpa-onnx/releases/tag/tts-models)，模型本体未放入包内。
- 字体为 Noto Sans CJK SC、Inter Tight、DejaVu Sans Mono，字体及相应许可在 assets/fonts。
- 场景照片取自 [Unsplash](https://unsplash.com/license)。用作本片的图片素材，与作者或品牌的背书无关。下列标识对应 sources.txt，原始尺寸请求宽度 2200 像素，质量参数 90。重新公开分发时请一并核对素材授权。

- [lake](https://images.unsplash.com/photo-1470770841072-f978cf4d019e?w=2200&q=90)
- [peak](https://images.unsplash.com/photo-1464822759023-fed622ff2c3b?w=2200&q=90)
- [sea](https://images.unsplash.com/photo-1507525428034-b723cf961d3e?w=2200&q=90)
- [sky](https://images.unsplash.com/photo-1475274047050-1d0c0975c63e?w=2200&q=90)
- [ny](https://images.unsplash.com/photo-1518391846015-55a9cc003b25?w=2200&q=90)
- [tokyo](https://images.unsplash.com/photo-1519608487953-e999c86e7455?w=2200&q=90)
- [dune](https://images.unsplash.com/photo-1509316785289-025f5b846b35?w=2200&q=90)
- [canoe](https://images.unsplash.com/photo-1476514525535-07fb3b4ae5f1?w=2200&q=90)
- [aurora](https://images.unsplash.com/photo-1531366936337-7c912a4589a7?w=2200&q=90)
- [snow](https://images.unsplash.com/photo-1469474968028-56623f02e42e?w=2200&q=90)
- [wave](https://images.unsplash.com/photo-1518837695005-2083093ee35b?w=2200&q=90)
- [forest](https://images.unsplash.com/photo-1441974231531-c6227db76b6e?w=2200&q=90)
- [flower](https://images.unsplash.com/photo-1490750967868-88aa4486c946?w=2200&q=90)
- [city](https://images.unsplash.com/photo-1492684223066-81342ee5ff30?w=2200&q=90)
- [shore](https://images.unsplash.com/photo-1475924156734-496f6cac6ec1?w=2200&q=90)
- [fuji](https://images.unsplash.com/photo-1493976040374-85c8e12f0c0e?w=2200&q=90)
- [car](https://images.unsplash.com/photo-1473448912268-2022ce9509d8?w=2200&q=90)
- [sunset](https://images.unsplash.com/photo-1500530855697-b586d89ba3ee?w=2200&q=90)
