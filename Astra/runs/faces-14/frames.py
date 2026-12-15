from pathlib import Path
import sys,json,uuid,subprocess,concurrent.futures,hashlib
sys.path.insert(0,'../../tools')
from finish import ff
from PIL import Image
def take(x):
 url=x['url'];i=str(uuid.UUID(x['id']))
 assert url.startswith('https://d8j0ntlcm91z4.cloudfront.net/') and url.endswith('.mp4')
 out=Path('images',i+'.webp')
 cmd=[ff(),'-nostdin','-v','error','-ss','0.7','-i','pipe:0','-frames:v','1','-vf',"scale='min(iw,720)':-2",'-f','image2pipe','-c:v','mjpeg','-q:v','2','-']
 import io,tempfile
 if not (out.is_file() and out.stat().st_size>0):
  b=subprocess.run(cmd[:cmd.index('pipe:0')]+[url]+cmd[cmd.index('pipe:0')+1:],capture_output=True,timeout=45)
  if not b.stdout:return dict(id=i,error=b.stderr.decode()[:120])
  im=Image.open(io.BytesIO(b.stdout));im.save(out,quality=85)
 with Image.open(out) as im:
  w,h=im.size
  im.thumbnail((90,160));im.save('proof/'+i+'.jpg',quality=87)
  return dict(id=i,hash=hashlib.sha256(out.read_bytes()).hexdigest(),width=w,height=h)
with concurrent.futures.ThreadPoolExecutor(3) as pool:
 results=list(pool.map(take,json.load(open("videoqueue.json"))))
 print(len(results),[r for r in results if 'error' in r][:3])
 json.dump(results,open('frames.json','w'))
