import hashlib,json,sqlite3,collections,sys,os,concurrent.futures as ft
from pathlib import Path
from PIL import Image,ImageDraw,ImageOps
base=Path.cwd().parents[1]
sys.path.insert(0,str(base/'tools'))
import casting
def read(p):return json.loads(Path(p).read_text())
def write(p,x):Path(p).write_text(json.dumps(x,indent=1,ensure_ascii=False))
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
work=Path.home()/'Documents/CREATIVE AUTOMATION/work'
root=Path.home()/'Documents/INNOVFIX REELS STUDIO/research/wardrobe'
h=base/'runs/higgsfield-select-01';f=base/'runs/faces-14'
active=read(base/'source/owner-visual-direction.json')['casting_feedback']
o=read(h/'owner-55.json');q=read(base/active['facial_review']['file'])
for data,l in [(o,'reference_review'),(q,'facial_review')]:
 assert sha(base/active[l]['file'])==active[l]['sha256']
hand=read(work.parent/'research/wardrobe/owner-selected-20261208/selected-references.json')
gar=casting.catalog()
assert set(hand['selected_ids'])=={k for k,g in gar.items() if g['state']=='selected'}
for x in hand['records']:
 assert gar[x['ref_id']]['source_id']==x['job_id'] and gar[x['ref_id']]['checksum']==x['preview_sha256']
holds=casting.NOTES['design_choices']['held_from_automatic_rotation']
db=sqlite3.connect('file:'+str(base/'memory.sqlite')+'?mode=ro',uri=True)
wdir=root/'hima-video-outfits-review-2026-12-01'
wm={x['outfit_id']:x for x in read(wdir/'wardrobe-manifest.json')['outfits']}
rows=[]
def add(kind,code,source,path,checksum,**kw):
 rows.append(dict(kind=kind,code=code,source=source,path=str(path),sha=checksum,**kw))
for g in gar.values():
 code=g['id']
 status='blocked' if code in active['excluded_outfits'] else 'held' if code in holds else 'selected' if casting.eligible(g,casting.preferences()) else 'pending'
 add('wardrobe',code,g['source_id'],g['path'],g['checksum'],title=g['garment'],family=g['category'],status=status,reason=holds.get(code,'Owner excluded this turquoise halter.' if status=='blocked' else ''),period=g['when'])
for fil in sorted(work.glob('higgsfield-*20261208/*catalog-private.json')):
 for x in read(fil):
  if x['ref_id'] in gar:continue
  add('archive',x['ref_id'],x['job_id'],x['preview_file'],x['preview_sha256'],status='pending')
for k,title,path,source,checksum in db.execute('select id,garment,path,source_id,checksum from wardrobe where state="pending" order by id'):
 m=wm[k];assert m['source_drive_id']==source and checksum==m['asset_sha256']
 add('drive',k,source,path,checksum,title=title,family=m['category'],detail=m['visible_garment_details'],week=m['source_collection'],time=m['source_time_seconds'],status='pending')
for cat,folder,marks in [('look',h,o),('face',f,q)]:
 marked={x['code']:x for x in marks['approved']}
 for x in read(folder/'catalog.json'):
  sel=x['code'] in marked
  if sel:assert all(marked[x['code']][key]==x[key] for key in ('id','sha256'))
  add(cat,x['code'],x['id'],folder/'images'/(x['id']+'.webp'),x['sha256'],marked=sel)
for x in read(base/'source/casting-library.json'):
 add('casting',x['id'],x['job'],base/'references'/(x['id']+'.webp'),x['checksum'])
def verify(x):
 p=Path(x['path'])
 if not p.exists() or sha(p)!=x['sha']:return x['kind']+x['code']
 with Image.open(p) as im:im.verify()
with ft.ThreadPoolExecutor(5) as pool:fail=[x for x in pool.map(verify,rows) if x]
print('verification failures',fail[:20],len(fail),flush=True)
assert not fail
write('inventory.json',rows)
print('sources',collections.Counter(x['kind'] for x in rows),len(set(x['source'] for x in rows)),len(set(x['sha'] for x in rows)),flush=True)
for key in ['source','sha']:
 d=collections.defaultdict(list)
 for x in rows:d[x[key]].append(x)
 print(key,collections.Counter(tuple(y['kind'] for y in group) for group in d.values() if len(group)>1),flush=True)
ent={}
for x in rows:
 if x['kind']=='casting' or x.get('marked')==False:continue
 k=x['source']
 if k not in ent:
  ref=x['code']
  if x['kind']=='wardrobe' and ref.startswith('H'):ref='S-'+ref
  ent[k]=dict(x,key=ref,roles=[],status=x.get('status','pending'))
 r=ent[k]
 if x['kind']=='wardrobe' and x['code'].startswith('R'):r['roles'].append('Wardrobe '+x['code'])
 if x['kind'] in ('look','face'):r['roles'].append(('Overall ' if x['kind']=='look' else 'Face ')+x['code'])
print('gallery',len(ent),collections.Counter(x['status'] for x in ent.values()),collections.Counter(x['kind'] for x in ent.values()),flush=True)
assert len(ent)==len({x['key'] for x in ent.values()})
gallery=list(ent.values());write('garments.json',gallery)
Path('thumb').mkdir(exist_ok=True)
def thumb(r):
 p=Path('thumb',r['key']+'.jpg')
 if not p.exists():
  with Image.open(r['path']) as im:
   im.thumbnail((385,620));ImageOps.exif_transpose(im).convert('RGB').save(p,quality=88)
with ft.ThreadPoolExecutor(4) as pool:list(pool.map(thumb,gallery))
for n in range(0,len(gallery),100):
 subset=gallery[n:n+100];out=Image.new('RGB',(10*98,((len(subset)+9)//10)*142),'#141416');draw=ImageDraw.Draw(out)
 for j,x in enumerate(subset):
  im=Image.open('thumb/'+x['key']+'.jpg');im.thumbnail((96,125));a=j%10*98;b=j//10*142
  out.paste(im,(a+(98-im.width)//2,b));draw.text((a+12,b+125),x['key'],'white')
 out.save('contact%d.jpg'%(n//100),quality=88)
