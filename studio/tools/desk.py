"""Offline planning and review. No scheduling, rendering, uploading or external calls."""
from pathlib import Path
from collections import Counter
import argparse, hashlib, json, re, unicodedata, math
base=Path(__file__).resolve().parents[1]
langs={'ta':'Tamil','te':'Telugu','kn':'Kannada','ml':'Malayalam','hi':'Hindi'}
blocks={'ta':0xb80,'te':0xc00,'kn':0xc80,'ml':0xd00,'hi':0x900}
def get(p):return json.loads(p.read_text())
def digest(x):
 return hashlib.sha256(x if type(x)==bytes else json.dumps(x,sort_keys=True,ensure_ascii=False,separators=(',',':')).encode()).hexdigest()
def norm(t):return ''.join(c for c in unicodedata.normalize('NFC',t).casefold() if unicodedata.category(c)[0] in 'LMN')
def text(s):return isinstance(s,str) and bool(s.strip())
def registry():
 cards=get(base/'brain/originals.json')
 if digest(cards)!=(base/'brain/approved-index.sha256').read_text().strip():raise ValueError('Reference set changed. Review the Drive provenance before promotion.')
 return {x['key']:x for x in cards}
def new(app,split,seconds,brief):
 if not text(app) or not text(brief) or not 0<seconds<=600:raise ValueError('Check brief and duration')
 cards=registry(); slots=[]
 for lang,n in split.items():
  if lang not in langs or type(n)!=int or not 1<=n<=1000:raise ValueError('Use positive counts and ta, te, kn, ml or hi')
  keys=[k for k,v in cards.items() if v['language']==lang]
  for i in range(n):
   slots.append(dict(id=f'{lang.upper()}-{i+1:03}',language=lang,study=keys[i%len(keys)],premise='',reply='',action='',native='',roman='',cta='',captions=[],revision=1,writer='',text_review={},approval={},take={},media_review={}))
 return dict(app=app,brief=brief,split=split,max_seconds=seconds,slots=slots)
def lock(b,s):
 return digest([{k:b[k] for k in ['app','brief','max_seconds']},{k:s[k] for k in ['id','language','study','premise','reply','action','native','roman','cta','captions','revision','writer']}])
def status(b):
 cards=registry(); slots=b['slots'];ids=[s['id'] for s in slots]
 if not slots or len(set(ids))!=len(ids) or Counter(s['language'] for s in slots)!=b['split']:raise ValueError('Count, language split or ID collision')
 if not text(b['app']) or not text(b['brief']) or not 0<b['max_seconds']<=600:raise ValueError('Invalid brief')
 collisions={k:Counter(norm(s[k]) for s in slots if text(s[k])) for k in ('native','premise','reply')}
 results=[]
 for s in slots:
  key=s['study'];lang=s['language'];h=lock(b,s);copy=s['native'];cap=s['captions']
  def state():
   if lang not in langs or key not in cards or cards[key]['language']!=lang:return 'HOLD_REFERENCE'
   if any(text(s[k]) and counts[norm(s[k])]>1 for k,counts in collisions.items()):return 'HOLD_DUPLICATE'
   if not all(text(s[k]) for k in ['premise','reply','action','native','cta','writer']):return 'WRITE'
   if not any(blocks[lang]<=ord(c)<blocks[lang]+128 for c in copy) or any(lo<=ord(c)<lo+128 for code,lo in blocks.items() if code!=lang for c in copy):return 'HOLD_LANGUAGE'
   if lang=='ta' and not text(s['roman']):return 'HOLD_REVIEW_COPY'
   if copy.count(s['cta'])!=1:return 'HOLD_CTA'
   if not isinstance(cap,list) or not all(text(x) for x in cap) or ' '.join(cap)!=copy:return 'HOLD_CAPTIONS'
   r=s['text_review'];a=s['approval']
   if r.get('lock')!=h:return 'TEXT_REVIEW'
   if not text(r.get('by')) or norm(r['by'])==norm(s['writer']) or not all(r.get(k) is True for k in ['register','logic','claims','parity','one_action','read_aloud']) or not text(r.get('heard_meaning')):return 'HOLD_COPY'
   if type(r.get('seconds')) not in [float,int] or not 0<r['seconds']<=b['max_seconds']:return 'HOLD_TIMING'
   if a.get('lock')!=h or not text(a.get('receipt')) or a.get('approved') is not True:return 'OWNER_TEXT'
   t=s['take'];m=s['media_review']
   if not t:return 'AWAIT_SEPARATE_PRODUCTION_ORDER'
   if t.get('lock')!=h or not text(t.get('job')) or not text(t.get('file')):return 'HOLD_LINEAGE'
   f=Path(t['file'])
   if not f.is_file() or f.suffix.lower() not in ['.mp4','.mov'] or f.stat().st_size==0 or f.stat().st_size>2000000000 or digest(f.read_bytes())!=t.get('sha256'):return 'HOLD_MASTER'
   if m.get('take_key')!=digest(t):return 'MEDIA_REVIEW'
   if not text(m.get('by')) or norm(m['by'])==norm(r['by']) or not text(m.get('evidence')) or not all(m.get(k) is True for k in ['native_listen','verbatim','no_restart','lip_sync','caption_pixels','caption_timing','continuity','realism','full_ending','rights']):return 'HOLD_MEDIA'
   if type(m.get('seconds')) not in (int,float) or not 0<m['seconds']<=b['max_seconds']:return 'HOLD_DURATION'
   return 'OWNER_RELEASE_REVIEW'
  results.append(dict(id=s['id'],status=state(),lock=h,take_key=digest(s['take']) if s['take'] else None))
 return results
def main():
 p=argparse.ArgumentParser();sub=p.add_subparsers(dest='cmd',required=True)
 a=sub.add_parser('plan');a.add_argument('name');a.add_argument('app');a.add_argument('brief');a.add_argument('split',nargs='+');a.add_argument('--seconds',type=float,default=10)
 for c in ['check','blind']:sub.add_parser(c).add_argument('name')
 args=p.parse_args()
 if not re.fullmatch('[a-zA-Z0-9_-]+',args.name):raise ValueError('Bad batch name')
 out=base/'batches'/(args.name+'.json')
 if args.cmd=='plan':
  split={}
  for part in args.split:
   code,count=part.split('=')
   if code in split:raise ValueError('Repeat language')
   split[code]=int(count)
  b=new(args.app,split,args.seconds,args.brief)
  with out.open('x') as f:json.dump(b,f,ensure_ascii=False,indent=2)
 else:b=get(out)
 if args.cmd=='blind':print(json.dumps([{k:s[k] for k in ('id','language','native')} for s in b['slots']],ensure_ascii=False,indent=2))
 else:print(json.dumps(status(b),indent=2))
if __name__=='__main__':main()
