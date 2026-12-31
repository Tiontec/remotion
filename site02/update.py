from pathlib import Path
import subprocess as sp,hashlib,zipfile,json,time
def gh(*args): return sp.check_output(['gh',*args],text=True)
api='repos/Tiontec/remotion/releases/'
def get():
 r=json.loads(gh('api',api+'501566621'))
 assert r['tag_name']=='lucida-promo-02' and not r['draft']
 return {a['name']:a for a in r['assets']}
def digest(p): return hashlib.sha256(p.read_bytes()).hexdigest()
old=get()
for f in Path('old').iterdir(): assert 'sha256:'+digest(f)==old[f.name]['digest']
new=Path('new')
for src in Path('old').glob('*.zip'):
 with zipfile.ZipFile(src) as z,zipfile.ZipFile(new/src.name,'w') as out:
  for m in z.infolist():
   name=m.filename
   sub=name.split('/',1)[1]
   p=new/sub
   if name.endswith('/film.py'): p=Path('projects/Dance-05/film.py')
   if name.endswith('/notes/Storyboard.jpg'): p=new/'Lucida-02-Storyboard.jpg'
   out.writestr(m,p.read_bytes() if p.is_file() else z.read(m))
 with zipfile.ZipFile(new/src.name) as z: assert not z.testzip()
sums=Path('old/SHA256SUMS.txt').read_text().splitlines()
(new/'SHA256SUMS.txt').write_text(''.join((digest(new/line[66:]) if (new/line[66:]).exists() else line[:64])+line[64:]+'\n' for line in sums))
files=list(new.iterdir())
assert len(files)==7 and all(f.name in old for f in files)
ready={}
for f in files:
 name='updated-'+f.name
 h='sha256:'+digest(f)
 ready[f.name]=h
 if name not in old:
  f.rename(new/name)
  gh('release','upload','lucida-promo-02',str(new/name))
  (new/name).rename(f)
time.sleep(4)
items=get()
assert all(items['updated-'+n]['digest']==h and items[n]['id']==old[n]['id'] for n,h in ready.items())
def rename(i,n):
 gh('api','-X','PATCH',api+'assets/'+str(i),'-f','name='+n)
changes=[]
try:
 for n in ready:
  rename(old[n]['id'],'previous-'+n)
  changes.append(n)
  rename(items['updated-'+n]['id'],n)
 time.sleep(4)
 final=get()
 assert all(final[n]['digest']==h for n,h in ready.items())
except:
 for n in reversed(changes):
  rename(items['updated-'+n]['id'],'updated-'+n)
  rename(old[n]['id'],n)
 raise
for n in ready:
 gh('api','-X','DELETE',api+'assets/'+str(old[n]['id']))
print(ready)
