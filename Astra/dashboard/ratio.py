"""Three local canvases from a locked master. No generation, no audio remix."""
import os, pathlib, shutil, subprocess, hashlib, json, re, tempfile
from pathlib import Path
LOCAL_FF=Path(__file__).resolve().parents[2]/'.astra-local'/('ffmpeg.exe' if os.name=='nt' else 'ffmpeg')
FF=os.getenv('ASTRA_FFMPEG') or shutil.which('ffmpeg') or (str(LOCAL_FF) if LOCAL_FF.is_file() else None) or str(Path.home()/'Documents/Codex/2026-11-30/hey/work/video-deps/imageio_ffmpeg/binaries/ffmpeg-macos-aarch64-v9.0')
SIZES={'V':('9x16',1080,1920),'S':('1x1',1080,1080),'H':('16x9',1920,1080)}
def digest(p):
    h=hashlib.sha256()
    with open(p,'rb') as fp:
        for buf in iter(lambda:fp.read(1024*1024),b''): h.update(buf)
    return h.hexdigest()
def save(f,obj):
    f.parent.mkdir(exist_ok=True,parents=True)
    with tempfile.NamedTemporaryFile('w',dir=f.parent,delete=False) as t:
        json.dump(obj,t,ensure_ascii=False,indent=2)
    os.replace(t.name,f)
def ff(*args):
    r=subprocess.run([FF,'-nostdin','-hide_banner','-loglevel','error',*map(str,args)],capture_output=True)
    if r.returncode:raise ValueError(r.stderr.decode(errors='replace')[-300:])
    return r.stdout
def check(f,w,h):
    audio=ff('-i',f,'-map','0:a:0','-c','copy','-f','hash','-').decode().strip()
    info=ff('-i',f,'-map','0:v:0','-c','copy','-f','framehash','-').decode()
    if not re.search(r'#dimensions\s+0:\s*'+str(w)+'x'+str(h)+r'\b',info):raise ValueError('Wrong canvas')
    stamps=[line.split(',')[2:4] for line in info.splitlines() if not line.startswith('#') and line]
    if not stamps or not audio:raise ValueError('Missing audio or picture')
    tb=re.search(r'#tb\s+0:\s*(\d+)/(\d+)',info)
    dur=sum(int(x[1]) for x in stamps)*int(tb[1])/int(tb[2])
    return dict(sha256=digest(f),audio=audio,frames=len(stamps),seconds=round(dur,4),width=w,height=h)
def export(source,approval,root):
    if approval.get('action')!='approve_and_submit' or not approval.get('qc_clear') or not approval.get('at'):raise ValueError('Missing approval')
    locked=approval['hash']
    if digest(source)!=locked:raise ValueError('Master changed since approval')
    stem=approval['stem']
    if not re.fullmatch('[A-Za-z0-9_-]+',stem):raise ValueError('Invalid filename')
    receipt=root/'verified.json'
    if receipt.exists():
        old=json.loads(receipt.read_text())
        if old['approval']!=approval or len(old['files'])!=3 or any(digest(root/x['file'])!=x['sha256'] for x in old['files']):raise ValueError('Existing delivery changed')
        return old
    root.parent.mkdir(exist_ok=True,parents=True)
    if root.exists():raise ValueError('Unverified existing folder')
    if shutil.disk_usage(root.parent).free<max(120000000,4*source.stat().st_size):raise ValueError('Insufficient space for exports')
    with tempfile.TemporaryDirectory(dir=root.parent) as td:
        base=Path(td)/'final'
        rows=[]
        for label,(canvas,w,h) in SIZES.items():
            target=base/canvas/(stem+'_'+label+'.mp4')
            target.parent.mkdir(parents=True)
            if label=='V':
                shutil.copyfile(source,target)
                master=target
                if digest(target)!=locked:raise ValueError('Portrait copy changed')
            else:
                bw,bh=(320,320) if label=='S' else (480,270)
                graph=(f'[0:v]split=2[b][f];[b]scale={bw}:{bh}:force_original_aspect_ratio=increase,crop={bw}:{bh},boxblur=12:2,scale={w}:{h},eq=brightness=-0.08:saturation=0.8,setsar=1[blur];'
                       f'[f]scale={w}:{h}:force_original_aspect_ratio=decrease:force_divisible_by=2:flags=lanczos,setsar=1[sharp];[blur][sharp]overlay=(W-w)/2:(H-h)/2:shortest=1,setsar=1,format=yuv420p[out]')
                ff('-i',master,'-filter_complex_threads','1','-filter_complex',graph,'-map','[out]','-map','0:a:0','-map_metadata','-1','-c:v','libx264','-crf','18','-threads','3','-preset','fast','-c:a','copy','-movflags','+faststart',target)
            props=check(target,w,h)
            if rows and any(props[k]!=rows[0][k] for k in ['audio','frames','seconds']):raise ValueError('Timing or audio mismatch')
            rows.append(dict(file=str(target.relative_to(base)),**props))
        record=dict(approval=approval,files=rows)
        save(base/'verified.json',record)
        base.rename(root)
    return record
