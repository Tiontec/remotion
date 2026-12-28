# 视频制作与发布工作流

按 `projects/<作品名>/` 分开管理作品。第一支影片位于 `projects/Dance/`。使用完整工程包时，以下工程内命令从解压后的 `Dance/` 目录运行。

第二剪位于 [projects/Dance-02](projects/Dance-02/)，请按该目录的 [工作流](projects/Dance-02/WORKFLOW.md) 重建音乐版和讲解版。在 Actions 里选择 **Render Dance 02**。下列第一期命令和旧版下载保持可用。

第三期 [澄影双端产品介绍](projects/Dance-03/) 使用原创配乐和 20 句独立旁白。按 [第三期工作流](projects/Dance-03/WORKFLOW.md) 重建，下载请查看 [第三期发布页](https://github.com/Tiontec/remotion/releases/tag/dance-v3.0.0)。以下具体构建命令用于第一期。

第 04 号作品为 [澄影 APP 宣传视频第一期](projects/Dance-04/)。[第一期发布页](https://github.com/Tiontec/remotion/releases/tag/%E6%BE%84%E5%BD%B1APP%E7%9A%84%E5%AE%A3%E4%BC%A0%E8%A7%86%E9%A2%91%E7%AC%AC%E4%B8%80%E6%9C%9F) 保留投稿时使用的中文标签。详见 [工程重建与剪辑流程](projects/Dance-04/WORKFLOW.md)。

第 05 号作品为 [澄影 APP 宣传片第二期《光的去向》](projects/Dance-05/)。查看 [发布页](https://github.com/Tiontec/remotion/releases/tag/lucida-promo-02) 或 [重建与剪辑流程](projects/Dance-05/WORKFLOW.md)。

## 开工与制作

1. 先看对应工程的 README、WORKFLOW、notes/cues.md 和 notes/evidence.md。核对现有版本、音源、素材范围、画幅、帧率和输出要求。后续作品另建目录，保留原工程和历史 Release。
2. 按 [Dance](https://github.com/vibe-motion/dance) 的方法从录音第一采样分析重拍。原曲、节奏点、旁白及字幕使用同一条时间线。给重要动作留提前量和停稳时间，逐处设计上一镜的轮廓、方向、速度如何传给下一镜。
3. 引用实拍时分别标注素材观察、测量估计与模拟结果。保留测量表和来源。先做代表帧，再做带声音预览。数字、字幕、镜头和音效一起验收。
4. 交付时保存可离线使用的已生成配音。字体带许可说明，音乐标明曲名、作者、来源。只收录实际使用的片段，核查画面、文件路径、地理位置、个人信息和音视频元数据。

## 生成成片与归档

在工程内安装 README 里的 FFmpeg、Mesa 和 Python 依赖。完整构建需要再安装 `opentimelineio==0.18.1`。

```bash
bash tools/build.sh
python3 tools/package.py
```

构建脚本重做配音混音、中文字幕、画面、MOV、时间线及质量检查。归档脚本把文件写入 `build/release/`。完整工程 ZIP 采用相对路径，解压后保留 build 里的音视频轨、OTIO 和字幕。全量 ZIP 另含两种成片与可单独下载的附件。

在 GitHub Actions 中也可手动运行 **Render Dance**。工作流只生成待检验的构建产物，不会自动对外发布。脚本和工作流不需要任何个人令牌。

## 验收与 GitHub 发布

- 检查文件时长、60 fps 时间戳、起始时间、音频声道和真峰值。检查片头、中段、片尾的音频偏移，以及转场前后和最后一帧。逐帧模拟只验证算法一致性。
- 解压工程，核对时间线引用的媒体，试渲染代表帧。复查每份可公开文件，排除令牌、签名材料、机器配置、私人原始音轨和未使用的镜头。
- 经授权后推送到目标仓库，按作品创建新标签，例如 `dance-v1.0.0`。新建 Release 草稿，上传全量包、MP4、MOV、完整源码 ZIP、分轨 ZIP、字幕、封面、缩略图、说明、工作流和 SHA-256 清单。使用中文说明内容与限制。
- 核对草稿的目标提交和每个资产的名称、大小、状态及摘要，全部上传成功后再正式发布、标记最新。回读 Release、确认下载地址有效，最终交付时直接列出成片、工程和全量包链接。
- 中断后先检查现有分支、标签、草稿及远端资产。只补传缺失项，保留已经通过校验的内容。公开版本如有实质修订，沿用新标签发布，保持旧链接可用。
