from PIL import Image
import json,numpy as np
from pathlib import Path
reject=set([6,12,29,39,42,43,44,45,46,47,48,49,51,59,66,74,76,77,85,90,96,103,115,116,125,130,131,132,133,135,137,143,144,145,148,152,172,173,175,187,196,198,200,208,213,214,218,220,223,224,227,228,232,235,236,247,248,259,263,271,272,273,277,279,283,288,292,303,304,305,306,307,308,309,310,313,314,316,319,320,325,329,330,340,342,343,348,354,356,360,362,363,365,366,368,370,371,374,376,381,391,395,397,398,400,403,408,409,411,412,413,414,415,416,417,418,424,428,431,445,446,448,449,450,452,453,455,456,463,469,474,480,484,487,488,489,490,491,493,494,495,496,497,499,506,508,509,510,513,515,516,517,518,519,520,521,523,525,529,530,531,532,533,535,536,537,538,540,542,543,545,547,549,551,553,554,555,557,558,559,560,561,562,564,565,566,567,568,569,570,571,572,573,574,575,578,587,588,590,591,592,604,605,606,607,612,613,614,615,619,620,622,626,629,630,631,633,634,639,642,644,646,647,648,649,650,651,657,671,681,682,683,684,694,695,701,711,713,714,725,727,730,732,733,746,747,750,752,759,760,763,766,769,771,772,775,778,780])
rows=json.load(open("queue.json"))
checks=list(map(json.loads,open("index.jsonl")))
data=[]; small=[];seen=set()
for i,(r,c) in enumerate(zip(rows,checks),1):
    assert r["id"]==c["id"]
    if i in reject or 'error' in c or c['tiny'] in seen:continue
    seen.add(c['tiny'])
    im=Image.open('proof/'+r['id']+'.jpg')
    small.append(np.array(im.resize((16,28)),dtype=np.float32).flatten())
    data.append((i,r,c))
X=np.array(small)/255
s=(X**2).mean(axis=1)
D=np.sqrt(np.maximum(0,s[:,None]+s[None,:]-2*(X@X.T)/X.shape[1]))
pairs=sorted((round(float(D[i,j]),3),data[i][0],data[j][0]) for i,j in zip(*np.where(np.triu(D<.115,1))))
print(len(data),pairs[:40])
remove={749,706,724,708,35,5,20,73,86,121,122,147,171,197,201,229,234,260,364,464,505,580}
data=[a for a in data if a[0] not in remove]
print(len(data))
assert len(data)==500
from hashlib import sha256
from concurrent.futures import ThreadPoolExecutor
from collections import Counter
data.sort(key=lambda a:(a[1]['date'],a[1]['id']),reverse=True)
Path('thumb').mkdir(exist_ok=True)
def thumb(pair):
    n,(_,r,c)=pair
    key='H%03d'%n
    src=Path('images',r['id']+'.webp')
    assert sha256(src.read_bytes()).hexdigest()==c['hash']
    with Image.open(src) as im:
        im.thumbnail((320,576))
        im.convert('RGB').save('thumb/'+key+'.jpg',quality=87,optimize=True)
    return dict(code=key,id=r['id'],date=r['date'],model=r['model'],width=c['width'],height=c['height'],sha256=c['hash'])
with ThreadPoolExecutor(4) as pool:
    out=list(pool.map(thumb,enumerate(data,1)))
assert len({r['id'] for r in out})==len({r['sha256'] for r in out})==500
print(Counter(r['date'] for r in out))
json.dump(out,open('catalog.json','w'),indent=2)
