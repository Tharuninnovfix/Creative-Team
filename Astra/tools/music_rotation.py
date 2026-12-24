"""One shuffled schedule per language. No downloads or playback on import."""
import random, math, subprocess
from collections import Counter,defaultdict
from memory import ROOT,emit,HERE,read,sha,fingerprint,Path,LANG,asset_path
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

def local_plan(slots,seed,eligible=None):
 if eligible is None:
  bank=shared_bank()
  if bank is None:raise ValueError('Install the shared four-track library before mixing')
  return shared_schedule(slots,bank,seed)
 bank=read(HERE/'approved/music/tracks.json')
 for k in eligible:
  t=bank[k]
  if sha(asset_path(t['file']))!=t['sha256']:raise ValueError('Track changed '+k)
  t['eligible']=True
 plan=schedule(slots,bank,seed)
 plan['recordings']={k:bank[k]['sha256'] for k in set(plan['picks'].values())}
 plan['scope']='Private review. Check any missing recordings by language and mood before export.'
 return plan

# Stable keys make the same four moods available across all five languages.
MOODS={
 'romantic':('romantic','love','heart','ప్రేమ','మనసు','காதல்','காதல','ಪ್ರೀತಿ','പ്രണയ','സ്നേഹ','प्यार','दिल'),
 'playful':('playful','teas','challenge','సరదా','ఛాలెంజ్','சவால்','குறும்பு','ತಮಾಷೆ','ಸವಾಲ','തമാശ','ചലഞ്ച്','मज़ा','चैलेंज'),
 'gentle':('gentle','lonely','quiet','miss you','ఒంటరి','తోడు','தனிமை','துணை','ಒಂಟಿ','ಜೊತೆ','ഒറ്റയ്ക്ക്','കൂട്ട്','अकेल','साथी'),
 'festive':('festive','fireworks','new year','party','న్యూ ఇయర్','ఫైర్‌వర్క్స్','పండగ','புத்தாண்டு','பட்டாசு','ಹೊಸ ವರ್ಷ','ಹೊಸವರ್ಷ','പുതുവർഷ','പുതുവത്സര','नया साल','नए साल','पटाखे')
}
SHARED_SIZE=len(MOODS)

def script_mood(item):
 explicit=item.get('music_mood')
 if explicit:
  if explicit not in MOODS:raise ValueError('Unknown music mood')
  return explicit
 text=' '.join([str(item.get(k,'')) for k in ('words','event','reason','voice')]+item.get('cues',[])).casefold()
 scores={m:sum(word in text for word in hints) for m,hints in MOODS.items()}
 return max(scores,key=scores.get) if any(scores.values()) else None

def shared_schedule(slots,bank,seed):
 if {v['mood'] for v in bank.values()}!=set(MOODS) or len(bank)!=SHARED_SIZE or len({v['sha256'] for v in bank.values()})!=SHARED_SIZE:
  raise ValueError('Supply one distinct verified recording per mood')
 groups=defaultdict(list)
 for slot in slots:
  if slot.get('ratio') or slot['lang'] not in LANG:raise ValueError('Only language originals can consume a track')
  groups[slot['lang']].append(slot)
 if len({s['id'] for s in slots})!=len(slots):raise ValueError('Duplicate creative ID')
 picks={};needs={};reasons={}
 for lang,group in sorted(groups.items()):
  order=sorted(bank)
  random.Random(fingerprint([seed,lang])).shuffle(order)
  usage=Counter();last=None
  for slot in group:
   mood=script_mood(slot)
   options=[k for k in order if not mood or bank[k]['mood']==mood]
   key=min(options,key=lambda k:(usage[k],k==last))
   picks[slot['id']]=key
   reasons[slot['id']]=dict(mood=bank[key]['mood'],basis='direction' if slot.get('music_mood') else 'dialogue' if mood else 'rotation')
   usage[key]+=1
   last=key
  needs[lang]=dict(originals=len(group),required=len(usage),selected=list(usage),shortfall=0)
 return dict(seed=seed,languages=needs,picks=picks,selection=reasons,ready=True,
             recordings={key:bank[key]['sha256'] for key in sorted(set(picks.values()))})

def shared_bank(folder=None):
 """Read a published or private set. Never fall back from a damaged private set."""
 if folder is None:
  private=ROOT/'.astra-local'/'shared-music'
  folder=private if private.exists() else HERE/'approved'/'shared-music'
 folder=Path(folder)
 catalog=folder/'catalog.json'
 if not folder.exists():return None
 if folder.is_symlink() or catalog.is_symlink() or not catalog.is_file():raise ValueError('Incomplete shared music catalog')
 bank=read(catalog)
 if set(bank)!={f'bg{i:02d}' for i in range(1,SHARED_SIZE+1)}:
  raise ValueError('Shared music catalog must contain bg01 through bg04')
 for key,row in bank.items():
  path=folder/row['file']
  if path.parent!=folder or path.is_symlink() or not path.is_file() or sha(path)!=row['sha256']:
   raise ValueError('Missing or changed music file for '+key)
  row.update(file=str(path),offset=0,language='shared')
 shared_schedule([],bank,'verify')
 return bank

def batch_music(items,name):
 slots=items
 bank=shared_bank()
 plan=shared_schedule(slots,bank,name) if bank else None
 needs={lang:dict(originals=n,distinct_tracks=plan['languages'][lang]['required'] if plan else target(n)) for lang,n in Counter(x['lang'] for x in slots).items()}
 return needs,plan

def install_private(folder):
 """Install a private verified set without committing any recordings."""
 import tempfile,shutil
 folder=Path(folder).resolve(strict=True)
 files=sorted(p for p in folder.iterdir() if p.is_file() and not p.is_symlink() and p.suffix.lower() in {'.mp3','.wav','.m4a','.flac','.ogg'})
 if len(files)!=SHARED_SIZE or {p.stem.lower() for p in files}!=set(MOODS):raise ValueError('Supply romantic, playful, gentle and festive audio files')
 base=ROOT/'.astra-local'
 base.mkdir(exist_ok=True)
 dest=base/'shared-music'
 if dest.exists():raise ValueError('A private library already exists. Preserve it for existing batches.')
 from finish import ff
 with tempfile.TemporaryDirectory(dir=base) as tmp:
  work=Path(tmp)/'shared-music';work.mkdir()
  bank={};seen=set()
  for n,src in enumerate(files,1):
   key=f'bg{n:02d}'
   out=work/(key+src.suffix.lower())
   shutil.copyfile(src,out)
   pcm=subprocess.check_output([ff(),'-nostdin','-v','error','-xerror','-i',str(out),'-t','10','-vn','-ac','1','-ar','16000','-f','s16le','-'])
   if len(pcm)<320000 or not any(pcm) or pcm in seen:
    raise ValueError('Need distinct, audible 10-second openings. Check '+src.name)
   seen.add(pcm)
   bank[key]=dict(file=out.name,sha256=sha(out),mood=src.stem.lower())
  emit(work/'catalog.json',bank)
  shared_bank(work)
  work.rename(dest)
 print('Verified and installed four private tracks. Keep the original license records.')

if __name__=='__main__':
 import argparse
 cli=argparse.ArgumentParser()
 cli.add_argument('--install-private',required=True,type=Path)
 install_private(cli.parse_args().install_private)
