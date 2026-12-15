from pathlib import Path
import sys,json,hashlib,subprocess,concurrent.futures as ft
from PIL import Image
sys.path.insert(0,'../../tools')
from finish import ff
a=json.load(open(Path.home()/'Documents/INNOVFIX REELS STUDIO/research/wardrobe/hima-video-outfits-review-2026-12-01/wardrobe-manifest.json'))['outfits']
Path('angles').mkdir(exist_ok=True)
def angle(r):
 f=Path(r['source_local_path']);k=r['outfit_id']
 assert hashlib.sha256(f.read_bytes()).hexdigest()==r['source_video_sha256']
 t=float(r['source_time_seconds'])
 out=Path('angles',k+'.jpg')
 for pos in [t+.6,max(0,t-.5),t]:
  if out.is_file() and out.stat().st_size>0:break
  subprocess.run([ff(),'-nostdin','-v','error','-ss',str(pos),'-i',str(f),'-frames:v','1','-vf','scale=360:-2,format=yuvj420p','-q:v','3',str(out)],check=False,capture_output=True)
 if not out.is_file():print('no frame',k);return None
 with Image.open(out) as im:im.verify()
 return k
with ft.ThreadPoolExecutor(3) as pool:print(len(list(pool.map(angle,a))))
