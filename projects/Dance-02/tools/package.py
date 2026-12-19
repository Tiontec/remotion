"""Package a clean checkout after tools/build.sh. The publish step is separate."""
from pathlib import Path
import hashlib,shutil,zipfile

root=Path(__file__).resolve().parents[1]
build=root/'build'
out=build/'release'
def sha(p):
    with p.open('rb') as file:return hashlib.file_digest(file,'sha256').hexdigest()
def pack(dest,entries):
    entries=list(entries)
    with zipfile.ZipFile(dest,'w',compression=zipfile.ZIP_DEFLATED,compresslevel=4) as z:
        for p,name in entries:
            if p.is_symlink() or not p.is_file():raise ValueError(p)
            mode=zipfile.ZIP_STORED if p.suffix.lower() in {'.zip','.mp4','.mov','.m4a','.jpg','.png','.pdf'} else zipfile.ZIP_DEFLATED
            z.write(p,name,compress_type=mode)
    with zipfile.ZipFile(dest) as z:
        if z.testzip():raise ValueError('CRC validation failed')
def main():
    out.mkdir(exist_ok=True,parents=True)
    files=[root/n for n in ['README.md','WORKFLOW.md','requirements.txt','art.py','device.py','dots.py','mix.py','motion.py','optics.py','plates.py','render.py','sequence.py','shots.py','valley.py']]
    for name in ['assets','notes','tools','data','automation']:
        for p in sorted((root/name).rglob('*')):
            if p.is_file() and not any(i.startswith(('.','__')) for i in p.relative_to(root).parts) and p.suffix in {'.md','.json','.sh','.yml','.py','.kt','.swift','.txt','.csv','.png','.jpg','.pdf','.wav','.m4a','.otf','.ttf'}:files.append(p)
    files.append(build/'Dance.srt')
    def rel(ps):return [(p,'Lucida-Zoom/'+str(p.relative_to(root))) for p in ps]
    pack(out/'Dance-Code.zip',rel(files))
    stems=[build/(i+'.wav') for i in ('voice','music','foley','score','ticks')]
    pack(out/'Dance-stems.zip',[(p,'Dance-stems/'+p.name) for p in stems+[build/'mix.wav',build/'narrated.wav']])
    extra=[build/'picture.mp4',build/'Dance-Music.otio',build/'Dance-Mandarin.otio']
    extra += [p for p in (build/'checks').rglob('*') if p.is_file() and p.suffix in {'.json','.jpg','.png'}]
    pack(out/'Dance-Edit.zip',rel(files+stems+extra))
    names={build/i:i for i in ('Dance-Mandarin.mp4','Dance-Music.mp4','Dance-Music.mov','Dance.srt')}
    names.update({root/'notes/cover.jpg':'Dance-cover.jpg',root/'notes/measurements.pdf':'Dance-analysis.pdf',build/'checks/music/board.jpg':'Dance-board.jpg',root/'WORKFLOW.md':'WORKFLOW.md',root/'automation/render-dance-02.yml':'render-dance-02.yml',root/'README.md':'README.md'})
    for p,n in names.items():shutil.copyfile(p,out/n)
    group=list(names.values())+['Dance-Edit.zip']
    pack(out/'Dance-complete.zip',[(out/n,'Dance-02/'+n) for n in group])
    all_names=group+['Dance-complete.zip','Dance-Code.zip','Dance-stems.zip']
    (out/'SHA256SUMS.txt').write_text(''.join(f'{sha(out/n)}  {n}\n' for n in sorted(all_names)))
if __name__=='__main__':main()
