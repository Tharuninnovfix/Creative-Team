"""Offline regression tests. Synthetic metadata only."""
from music_rotation import schedule,target,LANG,Counter
import writer,standard
from lock_policy import check_current
def simulate(split,seed):
 slots=[{'lang':l,'id':l+str(i)} for i in range(max(split.values())) for l,n in split.items() if i<n]
 bank={l+str(i):dict(language=l,eligible=True,sha256=l+str(i)) for l,n in split.items() for i in range(target(n))}
 plan=schedule(slots,bank,seed)
 assert plan['ready'] and plan==schedule(slots,bank,seed)
 for l,n in split.items():
  seq=[plan['picks'][x['id']] for x in slots if x['lang']==l]
  assert all(bank[x]['language']==l for x in seq)
  usage=Counter(seq)
  assert len(usage)==target(n) and max(usage.values())<=6
  assert max(usage.values())-min(usage.values())<=1
  if len(usage)>1:assert all(a!=b for a,b in zip(seq,seq[1:]))
 if len(slots)==30:assert list(usage.values())==[6]*5
 if len(slots)>20:assert schedule(slots,bank,seed+'2')['picks']!=plan['picks']
 first=next(iter(bank));bank['duplicate']=dict(bank[first]);bank[first]['eligible']=False
 assert schedule(slots,bank,seed)['ready']
 del bank['duplicate']
 assert not schedule(slots,bank,seed)['ready']
 print(len(slots),{lang:row['required'] for lang,row in plan['languages'].items()})
check_current()
simulate({'ta':30},'thirty')
simulate({'ta':1000},'thousand')
simulate(dict.fromkeys(LANG,200),'mixed')
simulate({'ta':1,'ml':2},'small')
assert 'handheld' in standard.GUIDE and 'invitation' in standard.VOICE
assert 'unhurried_invitation' in standard.EDIT_FLAGS
assert 'short invitation' in writer.seeds('ta',1,'close')['scripts'][0]['closing_task']
print('PASS regional rotation, distinct songs, fixed replay, shortage, pacing and camera rules')
