from pathlib import Path
import zipfile,hashlib,shutil,sys
a=Path(sys.argv[1]).resolve();a.mkdir(exist_ok=True)
p=Path(__file__).resolve().parent
files=sorted(f for f in p.rglob('*') if f.is_file())
def pack(name,pairs):
 with zipfile.ZipFile(a/name,'w') as z:
  for f,n in pairs:
   info=zipfile.ZipInfo(n,(2026,12,29,0,0,0));info.external_attr=0o100644<<16
   z.writestr(info,f.read_bytes())
pack('Lucida-02-Posters-All.zip',[(f,'Lucida-Posters/'+f.relative_to(p).as_posix()) for f in files])
mobile=[p/f'Phone/Lucida-{i:02}.png' for i in range(1,16)]+[p/x for x in ['Campaign/Final/Lucida-Douyin.png','Poster/first-proof.png','Poster/out/Lucida-Camera-Art.png','Poster/Art.png','Poster/Photograph.png','Poster/Douyin/Lucida-Launch.png']]
pack('Lucida-02-Posters-Phone.zip',[(f,f'Lucida-{i:02}.png') for i,f in enumerate(mobile,1)])
shutil.copyfile(p/'Sheets/Lucida-02-All.jpg',a/'Lucida-02-Posters.jpg')
shutil.copyfile(mobile[15],a/'Lucida-02-Douyin.png')
