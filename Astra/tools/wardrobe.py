"""Read only the selected references and verified account stills. Ignore old prompts."""
from memory import *
import shutil
A=Path.home()/'Documents/CREATIVE AUTOMATION'
BOOK=A/'work/reels-studio-merge-20261201/additional-source-pdfs/wardrobe-library-skill.pdf'
PICKS=A/'research/wardrobe/owner-selected-20261208/selected-references.json'
SOURCES=[PICKS,BOOK,DATA/'style-notes.json',A/'skills/innovfix-creative-production/references/owner-casting-variety-20261207.md',A/'skills/innovfix-creative-production/references/owner-glamour-direction.md',A/'work/owner-casting-night-20261207/owner-feedback.json',A/'work/owner-nightwear-casting-20261207/status.json',A/'work/owner-casting-videocall-20261207/status.json',A/'work/higgsfield-100-reference-catalog-20261208/owner-glamour-filter-clarification.json',DATA/'wardrobe.tsv',DATA/'hf-check.json',DATA/'scout.json']
def build():
 chosen=read(PICKS)['records'];live={x['id']:x for x in read(DATA/'hf-check.json')}
 fresh=read(DATA/'scout.json')
 candidates={x['ref_id']:dict(**live[x['job_id']],path=x['preview_file'],digest=x['preview_sha256']) for x in chosen}
 known=set()
 for f in (A/'work').glob('higgsfield-*20261208/*catalog-private.json'):
  known.update(x['job_id'] for x in read(f))
 if len(known)!=460 or any(x['id'] in known for x in fresh.values()):raise ValueError('Check catalog overlap')
 assets=HERE/'looks';assets.mkdir(exist_ok=True)
 looks=[]
 for key,family,when,label in manual('wardrobe.tsv'):
  picked=key in candidates
  x=candidates[key] if picked else fresh[key]
  if x['kind']!='image' or x['deleted'] or x['status']!='completed':raise ValueError(key)
  p=Path(x['path']);h=sha(p)
  if picked and x['digest']!=h:raise ValueError(key)
  dst=assets/(key+p.suffix)
  if not dst.exists():shutil.copyfile(p,dst)
  if sha(dst)!=h:raise ValueError('Local copy mismatch '+key)
  looks.append(dict(id=key,category=family,when=when,garment=label,source_id=x['id'],date=x['date'],original=str(p),path=str(dst),checksum=h,state='selected' if picked else 'suggested'))
 if len({i['id'] for i in looks})!=85 or {i['id'] for i in looks}!=set(candidates)|set(fresh) or len({i['source_id'] for i in looks})!=85:raise ValueError('Missing or duplicate IDs')
 styles=re.findall(r'^(WD_\w+) +· +(.+)$',Path(str(BOOK)+'.txt').read_text(),re.M)
 if len(styles)!=18:raise ValueError(styles)
 emit(DATA/'assets.json',dict(looks=looks,book=styles,source=str(BOOK),hashes={str(p):sha(p) for p in SOURCES}))
 print(Counter(x['state'] for x in looks))
if __name__=='__main__':build()
