"""Provider boundary and local edit desk. Every action runs once, in the foreground."""
from memory import *
from direct import safe,require,present
import standard as rules
import brand
import argparse,direct as d,finish,datetime,subprocess
def save(path,data):
 with path.open('x') as f:json.dump(data,f,ensure_ascii=False,indent=2)
 return path
def now():return datetime.datetime.now(datetime.timezone.utc).isoformat()
def packet(path,key,order,kind,model=None):
 bundle=d.package(path,order)
 item=next(x for x in bundle['items'] if x['id']==key)
 require((kind=='video')==('stills' in order),'Wrong order for this stage')
 rules.select(kind,model)
 if kind=='video':
  img=asset(path,key,'image')
  require(img['sha256']==item['still_hash'] and img['version']==item['version'],'Different starting image')
  params=rules.request(kind,item['motion'],img['job'],'1080p')
 else:params=rules.request(kind,item['still'])
 return dict(run=path.name,id=key,version=item['version'],kind=kind,order=order,params=params)
def folder(path,key,kind):
 require(kind in ('image','video'),'Unknown media type')
 return path/'media'/safe(key)/kind
def preflight(path,key,order,kind,model=None):
 p=packet(path,key,order,kind,model)
 root=folder(path,key,kind);root.mkdir(parents=True,exist_ok=True)
 require(not (root/'reservation.json').exists(),'Already reserved. Reconcile the job before doing anything else.')
 if kind=='video':
  h=d.package(path,order);f=path/('handoff-'+fingerprint(h)[:16]+'.json')
  if not f.exists():save(f,h)
 offer=dict(packet=p,digest=fingerprint(p),live_schema_checked=False,estimate_receipt='',credits=None,approved_cap=None,authorization='')
 emit(root/'quote-form.json',offer);return root/'quote-form.json'
def current(path,key,kind,p):
 require(p==packet(path,key,p['order'],kind,p['params']['model']),'Stale prompt, job or order')
def reserve(path,key,kind,q):
 p=q['packet'];rules.provider(kind,q);rules.validate(kind,p['params']);current(path,key,kind,p)
 require(q['digest']==fingerprint(p) and q['live_schema_checked'] is True and present(q['estimate_receipt']) and present(q['authorization']),'Check schema, current quote and scoped permission')
 require(all(type(q[k]) in (int,float) and math.isfinite(q[k]) for k in ('credits','approved_cap')) and 0<=q['credits']<=q['approved_cap'],'Cost outside the approved amount')
 root=folder(path,key,kind)
 return save(root/'reservation.json',dict(q,at=now()))
def bind(path,key,kind,job):
 root=folder(path,key,kind);q=read(root/'reservation.json')
 require(present(job) and q['digest']==fingerprint(q['packet']),'Bad reservation or job')
 current(path,key,kind,q['packet'])
 for f in path.parent.glob('*/media/*/*/job.json'):require(read(f)['job']!=job,'Job already registered')
 return save(root/'job.json',dict(job=job,request=q['digest'],at=now()))
def asset(path,key,kind):
 root=folder(path,key,kind);p=read(root/'reservation.json');j=read(root/'job.json');a=read(root/'asset.json')
 current(path,key,kind,p['packet']);rules.provider(kind,a,True)
 require(a['request']==j['request']==p['digest']==fingerprint(p['packet']) and a['job']==j['job'] and a['version']==p['packet']['version'] and sha(Path(a['file']))==a['sha256'],'Job or source changed')
 return a
def receive(path,key,kind,receipt):
 root=folder(path,key,kind);p=read(root/'reservation.json');j=read(root/'job.json');raw=Path(receipt['file']).resolve()
 current(path,key,kind,p['packet'])
 rules.provider(kind,receipt,True)
 require(receipt['job']==j['job'] and receipt['status']=='completed' and present(receipt['provider_receipt']) and receipt['settings_verified'] is True,'Confirm provider job, completion and effective settings')
 require(raw.is_file() and sha(raw)==receipt['sha256'] and j['request']==p['digest']==fingerprint(p['packet']),'Wrong source')
 finish.run(['-i',raw,'-map','0:v:0','-frames:v','1','-f','null','-'])
 if kind=='video':
  audio=subprocess.run([finish.ff(),'-v','error','-nostdin','-i',str(raw),'-map','0:a:0','-ac','1','-ar','8000','-t','11','-f','s16le','-'],check=True,capture_output=True).stdout
  require(len(audio)>0 and any(audio),'Missing or silent audio')
  require(not any(read(f)['sha256']==receipt['sha256'] for f in path.parent.glob('*/media/*/video/asset.json')),'Previously registered video')
 a=dict(receipt,file=str(raw),request=j['request'],version=p['packet']['version'],at=now())
 order=p['packet']['order']
 if kind=='image':
  proof=dict(file=str(raw),sha256=a['sha256'],version=a['version'],reviewer='',visible_detail='',comparison='',**dict.fromkeys('compared_to_roster adult distinct fit light face_readable scene continuity rights optical_detail hands_and_teeth fabric_edges light_consistent'.split(),False))
  if read(path/'brief.json').get('style') or norm(read(path/'brief.json')['app']) in ('haima','hima'):
   proof.update(dict.fromkeys(rules.PORTRAIT_CHECKS,False))
  doc=dict(order,versions={key:a['version']},stills={key:proof})
  d.continuity.verify_files(path.parent,doc)
  save(root/'asset.json',a)
  return save(root/'still-form.json',doc)
 save(root/'asset.json',a)
 cues=next(x['cues'] for x in read(path/'brief.json')['items'] if x['id']==key)
 return save(root/'cut-form.json',dict(**rules.speech_form(cues),version=a['version'],attempt='cut01',job=a['job'],file=a['file'],sha256=a['sha256'],transcript='',heard_by='',clean_text_free=False,times=[],timed_words=[],repeat_only_confirmed=False,**{'in':0,'out':rules.SECONDS}))
def source(path,key,s):
 a=asset(path,key,'video')
 require(all(s[k]==a[k] for k in ('file','sha256','job','version')),'Source does not match the completed video job')
 x=next(x for x in read(path/'brief.json')['items'] if x['id']==key)
 import continuous
 target=' '.join(x['cues']);tokens=rules.tokens
 require(present(s['heard_by']) and tokens(s['transcript'])==tokens(' '.join(s['heard_cues'])),'Transcribe the actual take in cue order')
 if tokens(s['transcript'])!=tokens(target):
  words=s.get('timed_words',[])
  require(words and tokens(' '.join(t[2] for t in words))==tokens(s['transcript']),'Supply heard, timed words for repeat repair')
  require(continuous.surplus(words,target),'Unresolved mismatch')
  require(s.get('repeat_only_confirmed') is True and s.get('no_extra_speech') is False,'Confirm the sole discrepancy is a repairable stutter')
  require(all(s.get(k) is True for k in ('pronunciation_ok','brand_ok','clean_ending')) and present(s.get('pronunciation_note')),'Hold pronunciation')
 else:rules.speech(s,x['cues'])
 return x
def edit(path,key,s):
 x=source(path,key,s);dest=path/(key+'-'+safe(s['attempt']))
 e=finish.edit(x,s,dest,rules.SECONDS)
 roman=dict(caption_cues=x['caption_cues'],caption_app=brand.caption_name(x['app'])) if 'caption_cues' in x else {}
 save(dest/'final-qc-form.json',dict(**roman,evidence=fingerprint(e),decision='pending',seen=False,heard=False,note='',two_framings=False,caption_match=False,lip_sync=False,styling_note='',**dict.fromkeys([*rules.EDIT_FLAGS,*rules.PLAYBACK_CHECKS],False),**rules.speech_form(x['cues'])))
 return save(dest/'playback.json',dict(evidence=fingerprint(e),editor='',playback_notes='',**dict.fromkeys(finish.checks,False)))
def playback(path,key,attempt):
 cut=path/(key+'-'+safe(attempt));ev=read(cut/'evidence.json');s=ev['input'];r=read(cut/'playback.json')
 specialist=None
 brief=read(path/'brief.json')
 if 'agents' in brief or brief.get('style') or norm(brief['app']) in ('haima','hima'):
  from controller import check_screen
  specialist=check_screen(cut,ev)
 x=source(path,key,s)
 if 'caption_cues' in x:require(ev.get('caption_cues')==x['caption_cues'] and ev.get('caption_app')==brand.caption_name(x['app']),'Caption source changed')
 require(s['attempt']==attempt,'Wrong edit attempt')
 finish.verify(read(path/'brief.json'),path,dict(id=key,version=s['version']),cut,r)
 return cut,dict(specialist=specialist,run=path.name,id=key,attempt=attempt,version=s['version'],evidence=fingerprint(ev),playback=fingerprint(r),exports={k:v['sha256'] for k,v in ev['pictures'].items()})
def owner_form(path,key,attempt):
 cut,info=playback(path,key,attempt)
 return save(cut/'owner-form.json',dict(info,owner='',decision='pending',note='',receipt=''))
def owner(path,key,decision):
 cut,info=playback(path,key,decision['attempt'])
 require(all(decision[k]==v for k,v in info.items()) and all(present(decision[k]) for k in ('owner','note','receipt')),'Record exact human decision and files')
 require(decision['decision'] in ('approve','revise','reject'),'Invalid owner decision')
 return save(cut/'owner.json',dict(decision,at=now()))
def verify(path,key,attempt):
 cut,info=playback(path,key,attempt);o=read(cut/'owner.json')
 require(all(o[k]==v for k,v in info.items()) and o['decision']=='approve' and all(present(o[k]) for k in ('owner','note','receipt')),'No matching owner approval')
 return 'OWNER APPROVED · local exports only · '+str(cut)
def main():
 ap=argparse.ArgumentParser();ap.add_argument('run');ap.add_argument('key')
 sp=ap.add_subparsers(dest='op',required=True)
 for op in ('preflight','reserve','bind','receive','edit','playback','owner','verify'):
  p=sp.add_parser(op)
  if op in ('preflight','reserve','bind','receive'):p.add_argument('kind',choices=['image','video'])
  if op=='preflight':p.add_argument('--model',default=None)
  if op in ('preflight','reserve','receive','edit','owner'):p.add_argument('file',type=Path)
  elif op=='bind':p.add_argument('job')
  else:p.add_argument('attempt')
 a=ap.parse_args();path=d.RUN/safe(a.run);key=safe(a.key);d.active(path)
 if a.op=='preflight':return preflight(path,key,read(a.file),a.kind,a.model)
 if a.op=='reserve':return reserve(path,key,a.kind,read(a.file))
 if a.op=='bind':return bind(path,key,a.kind,a.job)
 if a.op=='receive':return receive(path,key,a.kind,read(a.file))
 if a.op=='edit':return edit(path,key,read(a.file))
 if a.op=='playback':return owner_form(path,key,a.attempt)
 if a.op=='owner':return owner(path,key,read(a.file))
 return verify(path,key,a.attempt)
if __name__=='__main__':print(main())
