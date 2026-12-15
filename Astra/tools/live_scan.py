"""Stream authorized originals from their short-lived Drive downloads. Keep measurements, audio, small contact sheets only."""
import json,sys,subprocess,hashlib,concurrent.futures,os,tempfile,urllib.parse,threading
from pathlib import Path
from finish import ff
BASE=Path(__file__).resolve().parents[1]/'study'
DATA=BASE/'week-data'
catalog={x['id']:x for x in map(json.loads,(BASE/'new-weeks.jsonl').read_text().splitlines())}
def fetch(request):
 key,url=request;r=catalog[key];size=int(r['size'])
 out=DATA/key
 if out.with_suffix('.json').exists():return
 try:
  parsed=urllib.parse.urlsplit(url)
  assert parsed.scheme=='https' and parsed.hostname.endswith('.oaiusercontent.com') and '/files/' in parsed.path and 0<size<350000000
  with tempfile.TemporaryDirectory() as td:
   path=Path(td)/'original.mp4'
   if (BASE/'drive-test.mp4').exists() and key=='1FQd1GBjph_b5IpdXC430efXRqDs7HFK_':path=BASE/'drive-test.mp4'
   else:subprocess.run(['curl','--max-filesize',str(size+2048),'--max-time','90','--retry','1','-sf','-o',str(path),url],check=True,capture_output=True)
   assert path.stat().st_size==size
   pic=out.with_suffix('.jpg');au=out.with_suffix('.wav')
   raw=subprocess.run([ff(),'-nostdin','-v','info','-threads','1','-i',str(path),'-filter_threads','1','-map','0:a:0','-ac','1','-ar','16000','-c:a','pcm_s16le','-y',str(au),'-map','0:v:0','-vf','fps=0.65,scale=126:222:force_original_aspect_ratio=decrease,pad=126:222:(ow-iw)/2:(oh-ih)/2,tile=4x3','-frames:v','1','-threads','1','-q:v','4','-y',str(pic)],timeout=100,capture_output=True,check=True)
   import re
   dim=re.search(r'Video: .*?, (\d{3,4})x(\d{3,4})',raw.stderr.decode(errors='replace'))
   stats=dict(id=key,sha=hashlib.sha256(path.read_bytes()).hexdigest(),audio=hashlib.sha256(au.read_bytes()).hexdigest(),sheet=pic.is_file(),dimensions=list(map(int,dim.groups())) if dim else [])
   tmp=out.with_suffix('.tmp');tmp.write_text(json.dumps(stats));tmp.replace(out.with_suffix('.json'))
 except Exception as e:print('FAILED',key,type(e).__name__,getattr(e,'returncode',''),flush=True)
if __name__=='__main__':
 import time
 seen=set();deadline=time.monotonic()+1800
 with concurrent.futures.ThreadPoolExecutor(5) as pool:
  while time.monotonic()<deadline:
   for src in sorted(BASE.glob('.transfer*.ticket')):
    items=json.loads(src.read_text());src.unlink()
    for item in items:
     if item[0] not in seen:seen.add(item[0]);pool.submit(fetch,item)
   if (BASE/'.transfer.done').exists() or len(seen)==len(catalog):break
   time.sleep(1)
 print('processed',len(seen),flush=True)
