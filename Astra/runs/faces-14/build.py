import json,hashlib
from pathlib import Path
from PIL import Image,ImageDraw
from collections import Counter
rows=json.load(open('queue.json'))+json.load(open('videoqueue.json'))
proof=list(map(json.loads,open("index.jsonl")))+json.load(open("frames.json"))
prior=json.load(open('../higgsfield-select-01/catalog.json'))
seen={x['id'] for x in prior}
# Adjacent takes and repeated upload references grouped by matching visual details.
also={4:[10,11,144,145,146],12:[13,147,148],21:[24,149,150],26:[27],47:[152,195,196],54:[151],55:[155],56:[156],58:[154],69:[157,158,159,160],70:[86],80:[84,85],81:[88],83:[94],92:[93],102:[103],110:[127,162,163,168,169,170,171,172],115:[119,164,165,166,167],120:[121,122],181:[182,185],183:[184]}
aliases={j for group in also.values() for j in group}
exclusions=set(range(133,141))|{186,189,192,193,194,197,198,199,200,201,202}
# Centre x,y and field of view, measured on each 84px contact column.
positions="""36,45 36,49 37,44 30,43 39,43 37,38 38,35 36,45 37,38 - - 35,66
- 31,63 34,63 39,42 37,44 40,40 42,28 42,33 35,54 37,27 37,37 -
38,32 34,56 - 35,35 41,26 40,38 40,36 35,48 39,40 38,44 37,41 41,46
37,44 33,44 35,46 39,43 36,44 41,24 38,26 38,26 37,15 37,31 37,52 38,44
36,53 36,39 37,48 39,34 44,32 40,34 36,42 36,35 37,34 36,32 37,36 39,44
39,39 39,37 37,40 37,34 37,31 38,30 37,29 38,29 39,48 34,34 37,34 37,37
38,39 40,36 39,36 39,57 38,36 37,35 36,43 37,58 37,42 37,55 40,47 -
- - 36,42 - 37,32 40,53 39,44 37,40 - - 37,39 37,38
38,49 40,44 36,51 38,29 38,30 37,29 - 39,30 38,47 38,48 39,46 38,47
37,49 34,34 35,46 36,55 39,42 36,44 37,49 35,44 36,44 36,45 - 38,47
- - 36,36 41,37 40,46 35,44 - 37,36 35,45 37,40 37,39 37,43
- - - - - - - - 38,30 34,51 39,51 -
- - - - - - - - 37,44 - - -
- - - - 36,43 - - - - - - -
- - - - 40,37 35,42 37,43 36,44 38,40 36,49 37,43 38,38
36,39 - 36,37 - - - 33,42 39,44 - 25,40 37,52 -
- - - - - - - - - - 40,36 45,40 45,38""".split()
assert len(positions)==len(rows)==205
out=[];hashes=set();omitted=[]
for n,(x,c,pos) in enumerate(zip(rows,proof,positions),1):
 assert x['id']==c['id']
 if n in aliases|exclusions:continue
 assert pos!='-',n
 f=Path('images',x['id']+'.webp')
 assert c['hash']==hashlib.sha256(f.read_bytes()).hexdigest()
 assert x['id'] not in seen
 if c['hash'] in hashes:omitted.append(n);continue
 hashes.add(c['hash'])
 im=Image.open(f);w,h=im.size
 cx,cy=map(int,pos.split(','))
 size=45 if n in [12,14,15,21,26,47,49,50,51,70,76,80,82,90,112,126,132,142,143,180,203,204] else 61
 if n in [1,3,6,7,9,22,25,29,42,43,44,45,46,55,56,58,67,68,89,105,108,109,115,116,120,123,130,141,187,188,190,205]:size=71
 cy={4:50,12:59,45:18,50:30,65:37,69:52,76:51,80:52,82:51,90:50,106:52,109:58,112:46,115:56,120:56,123:42,124:42,125:46,128:44,130:46,132:43,142:36,143:35,174:51,175:39,176:32,177:48,178:51,180:22,203:37}.get(n,cy)
 if n in (142,143,180):size=40
 side=min(w,h,round(w*size/74))
 x0=max(0,min(w-side,round(w*cx/74-side/2)));y0=max(0,min(h-side,round(w*cy/74-side/2)))
 videos=sorted(set(v for k in [n]+also.get(n,[]) for v in rows[k-1]['videos']))
 out.append(dict(n=n,id=x['id'],sha256=c['hash'],date='2026-12-14',width=w,height=h,source=x['source'],videos=videos,box=[x0,y0,x0+side,y0+side],grouped=[rows[k-1]['id'] for k in also.get(n,[])]))
out.sort(key=lambda x:(not x['videos'],x['n']))
sheet=Image.new('RGB',(12*94,((len(out)+11)//12)*106),'#181818');d=ImageDraw.Draw(sheet)
for j,c in enumerate(out):
 code=c['code']='F%03d'%(j+1)
 im=Image.open('images/'+c['id']+'.webp').crop(c['box']);im.thumbnail((348,348))
 im.save('thumb/'+code+'.jpg',quality=91)
 im.thumbnail((92,90));p=j%12*94;q=j//12*106;sheet.paste(im,(p,q));d.text((p,q+89),str(c['n']),fill='white')
print(len(out),Counter(x['source'] for x in out),sum(bool(x['videos']) for x in out),omitted)
sheet.save('faces.jpg',quality=90)
json.dump(out,open('catalog.json','w'),indent=2)
