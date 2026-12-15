"""Reconcile the screened, local 1,000-image subset with the account archive."""
from memory import *
import shutil
def build():
 root=Path.home()/'Documents/INNOVFIX REELS STUDIO/research/wardrobe'
 archive={r['job']:x['local_files'] for x in read(root/'asset-index.json') for r in x['sources'] if r['type']=='account result'}
 old={x['source_id'] for x in read(DATA/'assets.json')['looks']}
 notes={'C%04d'%int(k):(theme,note) for k,theme,note in manual('observations.tsv')}
 library=read(DATA/'casting-library.json');seen=set();codes=set()
 dest=HERE/'references';dest.mkdir(exist_ok=True)
 for row in library:
  key=row['id'];job=row['job'];src=Path('account-previews')/row['file'];path=dest/(key+'.webp')
  if job in seen|old or row['checksum'] in codes or str(src) not in archive[job]:raise ValueError(key)
  if not path.exists():shutil.copyfile(root/src,path)
  if sha(path)!=row['checksum']:raise ValueError('Changed preview '+key)
  seen.add(job);codes.add(row['checksum'])
 if len(seen)!=1000 or not set(notes)<={r['id'] for r in library}:raise ValueError('Incomplete selection')
 print(len(seen),'unique image jobs,',len(notes),'observations')
if __name__=='__main__':build()
