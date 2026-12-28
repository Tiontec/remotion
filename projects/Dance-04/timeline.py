"""Build human-readable edit markers and losslessly chapter a completed master."""
import argparse,csv,subprocess
from pathlib import Path
from render import cues,stamp,N,FPS,BEAT,srt
segments=[
    (0,'澄影相机','树下的阳光从玻璃镜片里透出，退到安卓取景框，再推近 iOS 取景框。'),
    (16,'非线性丝滑变焦','点按三倍后减速到位，反向拖动时对数刻度先走，取景跟随。'),
    (32,'360° 全景','目标圆圈对齐、球面分格、本机拼接和 .sphere 文件互通。'),
    (56,'双摄片门全开','两幅 4∶3 取景合成一幅竖向 3∶4 构图。实际规格依机型而定。'),
    (72,'专业模式','通过夜路画面与刻度联动示意 ISO 和快门。'),
    (80,'调色盘','同一张河岸照片以连续地平线对比冷调、原色、暖调。'),
    (88,'实况照片','用静帧和时间轴示意实况回看。'),
    (96,'液态玻璃','车窗反光对齐镜片，折射随弧面变化。'),
    (104,'澄影相册','在副歌重拍展开相册，实拍时间相差 16 秒。滑块静息时文字保持清晰。'),
    (120,'玻璃水印','水印示意使用树下原片的光圈、等效焦距、曝光时间。'),
    (128,'个人方案','三种风格的卡片合成一个 JSON 文件。'),
    (136,'双端取景','从快门近景拉回两端实机截图。'),
    (144,'下一张，换你来拍','六张照片逐拍归拢，回到开场树下的阳光。'),
    (152,'雾峥奕与开源项目','澄影图标和 GitHub 地址随尾音停留。')]
def build():
    srt();Path('notes').mkdir(exist_ok=True)
    lines=[';FFMETADATA1','title=澄影相机 · 双端宣传片第一期','artist=雾峥奕 · Tiontec']
    table=['# 澄影相机 · 剪辑表','', '主时间线为 60 fps。章节以画面重心切换的拍点划分，起始帧从 0 计数。','', '|起始时间|拍|帧|章节|镜头设计|','|---|---:|---:|---|---|']
    for i,(beat,title,desc) in enumerate(segments):
        start=round(beat*BEAT*FPS);stop=N if i==len(segments)-1 else round(segments[i+1][0]*BEAT*FPS)
        lines+=['[CHAPTER]','TIMEBASE=1/60',f'START={start}',f'END={stop}',f'title={title}']
        table.append(f'|{stamp(start/FPS)}|{beat}|{start}|{title}|{desc}|')
    Path('notes/chapters.txt').write_text('\n'.join(lines)+'\n')
    Path('notes/story.md').write_text('\n'.join(table)+'\n')
    with open('notes/beats.csv','w',encoding='utf-8-sig') as f:
        w=csv.writer(f);w.writerow(['beat','start_second','frame_60fps','chapter'])
        for i in range(161):w.writerow([i,f'{i*BEAT:.6f}',round(i*BEAT*FPS),next((title for beat,title,_ in segments if beat==i),'')])
if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--master');p.add_argument('--out',default='Lucida-01.mp4')
    a=p.parse_args();build()
    if a.master:
        subprocess.run(['ffmpeg','-y','-loglevel','error','-i',a.master,'-i','assets/track.flac','-f','ffmetadata','-i','notes/chapters.txt','-map','0:v:0','-map','1:a:0','-map_metadata','2','-map_chapters','2','-c:v','copy','-c:a','aac','-b:a','256k','-metadata:s:a:0','language=und','-movflags','+faststart',a.out],check=True)
