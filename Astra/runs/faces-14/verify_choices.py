"""Validate this gallery's owner export. Never infer disapproval from a missing mark."""
import sys, json, hashlib
from pathlib import Path
from collections import Counter
from PIL import Image,ImageDraw
from html import escape
here=Path(__file__).resolve().parent
catalog=json.loads((here/'catalog.json').read_text())
by={r['code']:r for r in catalog}
def digest(f):return hashlib.sha256(f.read_bytes()).hexdigest()
def verify(data):
 if data['batch']!='astra-facial-looks-14-'+catalog[0]['sha256'][:10]:raise ValueError('Wrong gallery')
 seen=set();approved=[]
 for m in data['items']:
  k=m['code'];r=by[k]
  if k in seen or m['state'] not in ('pending','approve') or any(m[i]!=r[i] for i in ('id','sha256')):raise ValueError(k)
  seen.add(k)
  if m['state']=='pending':continue
  if r['sha256']!=digest(here/'images'/(r['id']+'.webp')):raise ValueError('Changed preview '+k)
  if not isinstance(m['tags'],list) or not isinstance(m['note'],str):raise ValueError('Invalid notes')
  approved.append(dict(code=k,id=r['id'],sha256=r['sha256'],tags=m['tags'],note=m['note'],source=r['source']))
 if data['approved']!=[r['code'] for r in approved] or not approved:raise ValueError('Empty or inconsistent approvals')
 return approved
def export(f):
 data=json.loads(f.read_text())
 rows=verify(data)
 proof=dict(scope='Facial styling only',batch=data['batch'],exported=data['exported'],export_sha256=digest(f),unmarked=len(by)-len(rows),approved=rows)
 out=here/('choices-'+digest(f)[:12]+'.json')
 out.write_text(json.dumps(proof,ensure_ascii=False,indent=2)+'\n')
 print(out.name,len(rows),proof['unmarked'],Counter(x['source'] for x in rows),[(r['code'],r['tags'],r['note']) for r in rows if r['tags'] or r['note']])
 for start in range(0,len(rows),42):
  group=rows[start:start+42]
  im=Image.new('RGB',(7*165,((len(group)+6)//7)*185),'#202020');d=ImageDraw.Draw(im)
  for i,r in enumerate(group):
   im1=Image.open(here/'thumb'/(r['code']+'.jpg'));im1.thumbnail((162,162))
   a=i%7*165;b=i//7*185;im.paste(im1,(a,b));d.text((a+2,b+163),r['code'],fill='white')
  im.save(here/('selected-%d.jpg'%start),quality=94)
 return rows
if __name__=='__main__':
 if len(sys.argv)>1:export(Path(sys.argv[1]))
 else:
  files=sorted((Path.home()/'Downloads').glob('Astra-faces-14*.json'),key=lambda f:f.stat().st_mtime)
  if files:export(files[-1])
  else:print('No export found')
