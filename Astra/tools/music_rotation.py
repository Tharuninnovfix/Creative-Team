"""One shuffled schedule per language. No downloads or playback on import."""
import random, math
from collections import Counter,defaultdict
from memory import HERE,read,sha,fingerprint,Path,LANG,asset_path
from standard import VISUAL

def target(count):
 if type(count)!=int or count<0:raise ValueError('Invalid number of originals')
 return math.ceil(count/VISUAL['music_rotation']['originals_per_track'])

def schedule(slots,bank,seed):
 groups=defaultdict(list)
 for row in slots:
  if row.get('ratio') or row.get('lang') not in LANG:raise ValueError('Expected originals with a supported spoken language')
  groups[row['lang']].append(row['id'])
 ids=[x['id'] for x in slots]
 if len(set(ids))!=len(ids):raise ValueError('Duplicate creative ID')
 picks={};needs={};used=set()
 for lang,items in sorted(groups.items()):
  n=target(len(items))
  rng=random.Random(fingerprint([seed,lang,items]))
  pool=sorted(k for k,v in bank.items() if v['language']==lang and v.get('eligible') is True)
  rng.shuffle(pool);tracks=[]
  for k in pool:
   v=bank[k];rid=v.get('recording_id') or v['sha256']
   if rid in used or v['sha256'] in used:continue
   tracks.append(k);used.update([rid,v['sha256']])
   if len(tracks)==n:break
  needs[lang]=dict(originals=len(items),required=n,selected=tracks,shortfall=n-len(tracks))
  if len(tracks)<n:continue
  sequence=[]
  while len(sequence)<len(items):
   order=tracks.copy();rng.shuffle(order)
   if sequence and len(order)>1 and order[0]==sequence[-1]:
    j=rng.randrange(1,len(order));order[0],order[j]=order[j],order[0]
   sequence.extend(order)
  picks.update(zip(items,sequence))
 return dict(seed=seed,languages=needs,picks=picks,ready=len(picks)==len(ids))

def local_plan(slots,seed,eligible):
 bank=read(HERE/'approved/music/tracks.json')
 for k in eligible:
  t=bank[k]
  if sha(asset_path(t['file']))!=t['sha256']:raise ValueError('Track changed '+k)
  t['eligible']=True
 plan=schedule(slots,bank,seed)
 plan['recordings']={k:bank[k]['sha256'] for k in set(plan['picks'].values())}
 plan['scope']='Private review. Check any missing recordings by language and mood before export.'
 return plan
