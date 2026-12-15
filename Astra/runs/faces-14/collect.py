import json, subprocess, concurrent.futures, hashlib, time
from pathlib import Path
from urllib.parse import urlparse
from PIL import Image
from uuid import UUID
def collect(x):
    url=x['url']
    p=urlparse(url)
    assert p.scheme=='https' and p.netloc in ['d8j0ntlcm91z4.cloudfront.net','cdn.higgsfield.ai','d2ol7oe51mr4n9.cloudfront.net']
    name=str(UUID(x['id']))
    dest=Path('images',name+'.webp')
    if dest.exists() and Path("proof",name+".jpg").is_file() and name in old: return old[name]
    for attempt in range(2):
        try:
            if not dest.exists():
                part=dest.with_suffix('.part')
                subprocess.run(['curl','-fsS','--max-time','22','--max-filesize','13000000','-o',str(part),url],stderr=subprocess.PIPE,check=True)
                part.replace(dest)
            with Image.open(dest) as im:
                assert im.format in ['WEBP','JPEG','PNG','AVIF'] and im.width*im.height<=30000000
                w,h=im.size
                im.thumbnail((840,1360))
                small=im.convert('RGB')
                small.save(dest,'WEBP',quality=87)
                im.thumbnail((90,160))
                tiny=im.convert('RGB')
                tiny.save('proof/'+name+'.jpg',quality=87)
                return dict(id=name,width=w,height=h,hash=hashlib.sha256(dest.read_bytes()).hexdigest(),tiny=hashlib.sha256(tiny.tobytes()).hexdigest())
        except Exception as err:
            if attempt: return dict(id=name,error=str(err)[:80])
            time.sleep(0.45)
Path('proof').mkdir(exist_ok=True)
old={e["id"]:e for e in map(json.loads,open("index.jsonl")) if "hash" in e}
rows=json.load(open('queue.json'))
with concurrent.futures.ThreadPoolExecutor(10) as pool,open('index.jsonl','w') as out:
    for i,r in enumerate(pool.map(collect, rows)):
        print(json.dumps(r),file=out,flush=True)
        if i%100==99: print(i+1,flush=True)
