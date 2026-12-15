"""Contact board for comparing actual new stills with earlier scoped handoffs."""
from memory import *
from html import escape
def roster(root):
 seen={}
 for path in sorted(root.glob('*/handoff-*.json'),key=lambda p:p.stat().st_mtime_ns):
  h=read(path)
  for k,r in h['authorization'].get('stills',{}).items():
   seen[r['sha256']]=(path.parent.name,k,r['file'])
 return seen
def blocked():
 return {x['checksum'] for x in read(DATA/'casting-library.json')+read(DATA/'assets.json')['looks']}
def verify_files(root,order):
 old=roster(root);refs=blocked();current=set()
 if set(order['versions'])!=set(order['stills']):raise ValueError('Still list must match the selected versions')
 for k,r in order['stills'].items():
  p=Path(r['file']);h=r['sha256']
  if h in refs or h in current:raise ValueError('Reference or repeated source image')
  if h in old and old[h][:2]!=(order['run'],k):raise ValueError('Still previously used in another assignment')
  if not p.is_file() or sha(p)!=h:raise ValueError('Still missing or changed')
  current.add(h)
def board(root,order):
 verify_files(root,order)
 path=root/order['run'];cards={x['id']:x for x in read(path/'brief.json')['items']}
 def card(k,p,caption):
  src=escape(Path(p).resolve().as_uri())
  return '<article><a href="'+src+'"><img loading="lazy" src="'+src+'"></a><p><b>'+escape(k)+'</b> '+escape(caption)+'</p></article>'
 fresh='';past=''
 for k,r in order['stills'].items():
  fresh+=card(k,r['file'],cards[k]['cast'])
 prior=roster(root)
 for h,(run,key,p) in reversed(list(prior.items())):
  if run==order['run'] and key in order['stills'] and order['stills'][key]['sha256']==h:continue
  if not Path(p).is_file() or sha(Path(p))!=h:raise ValueError('Missing or changed comparison still '+run+'/'+key)
  past+=card(run+' / '+key,p,'')
 page='''<!doctype html><meta charset="utf-8"><title>Presenter review</title><style>body{background:#f7f4ee;color:#243e35;font:16px/1.5 system-ui;margin:3%}section{display:grid;grid-template-columns:repeat(auto-fill,minmax(240px,1fr));gap:18px}article{background:white;padding:12px}img{width:100%;height:340px;object-fit:contain}</style><h1>New stills</h1><p>Compare faces at full size. Imagine the same hairstyle and clothing on both. Check outline, jaw, eye spacing, nose, smile and cheek movement. Hold a close lookalike or a view too obscured to tell. Record the closest comparison and visible differences in the order.</p>'''
 out=path/('comparison-'+fingerprint(order['versions'])[:12]+'.html')
 out.write_text(page+'<section>'+fresh+'</section><h2>Prior stills</h2><section>'+(past or 'No earlier still handoffs on file.')+'</section>')
 return out
