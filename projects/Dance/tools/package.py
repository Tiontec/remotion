"""Archive only the film source, media and documentation listed here."""
from pathlib import Path
import hashlib, shutil, zipfile, subprocess, os, json
from importlib.util import find_spec

project = Path(__file__).resolve().parents[1]
repo = project.parents[1]
build = project / "build"
release = build / "release"
release.mkdir(exist_ok=True,parents=True)
def digest(p):
    with p.open("rb") as r:
        return hashlib.file_digest(r,"sha256").hexdigest()
def archive(name,items):
    filename = release / name
    with zipfile.ZipFile(filename,"w",compression=zipfile.ZIP_DEFLATED,compresslevel=4) as z:
        for path,arcname in items:
            if not path.is_file() or path.is_symlink():
                raise ValueError(str(path))
            method = zipfile.ZIP_STORED if path.suffix in {".mp4",".mov",".jpg",".png",".zip",".mp3"} else zipfile.ZIP_DEFLATED
            z.write(path,str(arcname),compress_type=method)
    with zipfile.ZipFile(filename) as z:
        if z.testzip() is not None: raise ValueError("Bad CRC in "+name)
    return filename
def copy(p,name):
    shutil.copyfile(p,release/name)
    return release/name
def probe(path):
    return json.loads(subprocess.check_output(["ffprobe","-v","error","-of","json","-show_streams",path]))["streams"]
def picture_hash(path):
    return subprocess.check_output(["ffmpeg","-loglevel","error","-i",path,"-map","0:v:0","-c","copy","-f","hash","-hash","sha256","-"])
mp4,mov=build/"Dance.mp4",build/"Dance.mov"
for f,acodec in [(mp4,"aac"),(mov,"pcm_s16le")]:
    v,a=probe(f)
    assert v["nb_frames"]=="2502" and v["r_frame_rate"]=="60/1"
    assert a["codec_name"]==acodec and a["channels"]==2
    assert abs(float(a["duration"])-41.7)<.001
assert picture_hash(mp4)==picture_hash(mov)==picture_hash(build/"picture.mp4")
stems=[build/(x+".wav") for x in ["voice","music","foley","mix"]]
source=[]
files=["README.md","WORKFLOW.md","requirements.txt","art.py","check.py","device.py","dots.py","mix.py","motion.py","optics.py","render.py","shots.py","valley.py","tools/build.sh","tools/package.py","tools/timeline.py","tools/validate.py","tools/voice.py","build/Dance.otio","build/picture.mp4","build/Dance.srt"]
for folder in ["assets","notes","data","build/checks"]:
    for p in sorted((project/folder).rglob("*")):
        if p.is_file() and not any(x.startswith((".","__")) for x in p.relative_to(project).parts) and p.suffix.lower() in {".png",".jpg",".ttf",".otf",".mp3",".wav",".json",".pdf",".md",".py",".csv",".txt",".swift",".kt"}:
            files.append(p.relative_to(project))
for p in [project/q for q in files]+stems:
    source.append((p,Path("Dance")/p.relative_to(project)))
workflow=repo/"WORKFLOW.md"
actions=repo/".github/workflows/render-dance.yml"
if not (repo/"projects"/"Dance").is_dir():
    workflow=project/"automation"/"WORKFLOW.md"
    actions=project/"automation"/"render-dance.yml"
if not actions.exists(): actions=repo/"automation"/"render-dance.yml"
source.extend([(workflow,"Dance/automation/WORKFLOW.md"),(actions,"Dance/automation/render-dance.yml")])
deliver=[
 copy(mp4,"Dance.mp4"),copy(mov,"Dance.mov"),
 archive("Dance-source.zip",source),
 archive("Dance-stems.zip",[(f,"Dance-stems/"+f.name)for f in stems]),
 copy(build/"Dance.srt","Dance.srt"),copy(project/"notes/cover.jpg","Dance-cover.jpg"),
 copy(project/"notes/measurements.pdf","Dance-analysis.pdf"),
 copy(build/"checks/board.jpg","Dance-board.jpg"),
 copy(workflow,"WORKFLOW.md"),copy(actions,"render-dance.yml"),
]
deliver.append(archive("Dance-complete.zip",[(p,"Dance-complete/"+p.name)for p in deliver]))
(release/"SHA256SUMS.txt").write_text("".join(f"{digest(p)}  {p.name}\n" for p in deliver))
print("Release directory",release)
