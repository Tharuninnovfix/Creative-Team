from pathlib import Path
from PIL import Image,ImageDraw
import json,hashlib
src=Path.home()/'Downloads/Astra-looks-01.json'
cat=json.load(open("catalog.json"));bycode={x["code"]:x for x in cat}
payload=json.loads(src.read_bytes())
assert payload["batch"]=="astra-higgsfield-select-01-"+cat[0]['sha256'][:10]
ids=payload['approved']
assert len(ids)==len(set(ids))==55 and ids==[x["code"] for x in payload['items'] if x["state"]=="approve"]
print([(i["code"],i["tags"],i["note"]) for i in payload["items"] if i["note"] or i["tags"]])
approved=[]
for z in payload['items']:
 if z['state']!='approve': continue
 row=bycode[z['code']]
 assert all(z[k]==row[k] for k in ('code','id','sha256'))
 f=Path('images',row['id']+'.webp')
 assert hashlib.sha256(f.read_bytes()).hexdigest()==row['sha256']
 approved.append({**row,"tags":z['tags'],"note":z['note']})
Path("owner-55.json").write_text(json.dumps(dict(batch=payload['batch'],exported=payload['exported'],export_sha256=hashlib.sha256(src.read_bytes()).hexdigest(),approved=approved,unmarked=445,skipped=0),indent=2))
for n in range(0,55,30):
 sub=ids[n:n+30]
 im=Image.new("RGB",(6*168,5*305),'#131313');d=ImageDraw.Draw(im)
 for j,c in enumerate(sub):
  th=Image.open('thumb/'+c+'.jpg');th.thumbnail((165,282));p=j%6*168;q=j//6*305;im.paste(th,(p,q));d.text((p+3,q+283),c,fill="white")
 im.save("approved-%s.jpg"%n,quality=92)
