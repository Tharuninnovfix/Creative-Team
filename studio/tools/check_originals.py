from build import *
from datetime import datetime
seen=set();out=[]
for name,dirname in [('Finished','haimaf-drive-review'),('Vertical','hima-vertical-history')]:
 folder=R/dirname
 for x in rows(folder/'video-index.jsonl'):
  if name=='Vertical' and not x['included_9_16']:continue
  p=folder/'originals'/x['local_file']
  actual=sha(p) if p.is_file() else ''
  audio=x.get('audio_sha256') or ''
  out.append(dict(pool=name,id=x['id'],path=x['path'],group=x.get('source_group',x['collection']),language=x.get('language') or x.get('language_hint'),file=str(p),url=x['url'],duration=x['duration_seconds'],verified=actual==x['sha256'] and bool(actual),sha=actual,audio_hash=audio,repeat_audio=bool(audio and audio in seen),status='ARCHIVE ONLY'))
  if audio:seen.add(audio)
table(audit/'originals.csv',out)
print(len(out),len(set(x['sha'] for x in out)),len(seen),sum(not x['verified'] for x in out))
