"""Astra foreground controller. Read-only agents supply evidence. Nothing here calls a provider."""
from memory import *
import brand
import standard as rules
import direct as d, production as p, casting, argparse
from direct import require, safe, present
from delivery import save
from decimal import Decimal
ROLES=['astra_regional_writer','astra_script_qc','astra_creative_director','astra_final_qc']
# Dashboard audit remains a separate, on-request role outside production.
DASHBOARD_ROLE='astra_dashboard'
def agent(role):
 require(role in [*ROLES,DASHBOARD_ROLE],'Unregistered specialist')
 f=HERE.parent/'.codex'/'agents'/(role+'.toml')
 require(('name = "'+role+'"') in f.read_text() and 'sandbox_mode = "read-only"' in f.read_text(),'Check specialist definition')
 return dict(role=role,instructions=sha(f))
def handoff(app):
 from commercial import COLORS
 app=brand.spoken_name(app)
 return dict(app=app,caption_app=brand.caption_name(app),writing_skill='SKILL.md',writer=foreground_writer(),
             specialists={r:agent(r) for r in [*ROLES,DASHBOARD_ROLE]},
             voice=brand.voice(rules.VOICE,app),captions=COLORS,
             instructions=[
              'Use app for speech and caption_app for the closing subtitle. Use text highlights without boxes, bars or lines.',
              'Use the current three-beat master and its matching three Roman phrases from the writing skill.',
              'Retain the exact native transcript for playback QC. Inspect the Roman captions and language-specific accent in each export.',
              'Pass the voice field to the director for this campaign. Keep dashboard audit separate from production.',
              'Role metadata is not an approval or evidence that a specialist ran.'])
def inspect_rows(name):
 root=p.REQUESTS/safe(name);brief=read(root/'request.json');rows=[]
 for lang in brief['split']:
  for f in sorted(root.glob(lang+'-*/plan.json')):
   _,_,_,group=p.batch(name,f.parent.name)
   rows.extend(group)
 require(rows and Counter(r['lang'] for r in rows)==brief['split'] and len(set(x['id'] for x in rows))==len(rows),'Incomplete batch')
 return rows
def foreground_writer():
 return dict(role='foreground_writer',rules=fingerprint(rules.VISUAL))
def independent(rows,doc):
 require(doc['writer'] in (foreground_writer(),agent(ROLES[0])) and doc['reviewer']==agent(ROLES[1]),'Check independent roles')
 if doc['writer']==foreground_writer():
  for r in rows:
   if set(r)=={'id','version','flags'}:continue  # Already version-locked direction references.
   hi=rules.VISUAL['pace'][r['lang']][1]
   require(r['words']<=hi or doc.get('pace_note',{}).get(r['id']),'Check dialogue length '+r['id'])
 index={x['id']:x for x in doc['reviews']}
 require(len(index)==len(rows)==len(doc['reviews']),'Review every item once')
 for r in rows:
  q=index.get(r['id'],{})
  require(not r['flags'] and q.get('version')==r['version'] and q.get('decision')=='pass' and present(q.get('note')),'Writing hold '+r['id'])
def production_clearance(base,rows,keys):
 chosen=[r for r in rows if r['id'] in keys]
 require(len(chosen)==len(keys)>0,'Select valid drafts')
 file=base/'script-qc.json'
 if not file.exists() and base.parent.name!='writing':file=base.parent/'script-qc.json'
 require(file.exists(),'Independent script review required for this batch')
 doc=read(file)
 subset=dict(doc,reviews=[q for q in doc['reviews'] if q['id'] in keys])
 independent(chosen,subset)
 return subset
def approve_direction(b):
 require('agents' in b,'Use the agent workflow to prepare production')
 proof=b['agents'];rows=[]
 for x in b['items']:
  rows.append(dict(id=x['writing_id'],version=x['writing_version'],flags=[]))
 independent(rows,proof['writing'])
 require(proof['direction']==agent(ROLES[2]) and present(proof.get('director_note')),'Record the creative director handoff')
def check_screen(cut,ev):
 evidence=cut/'final-qc.json'
 require(evidence.exists(),'Need independent final QC')
 q=read(evidence)
 require(q['agent']==agent(ROLES[3]) and q['evidence']==fingerprint(ev) and q['decision']=='pass' and q.get('seen') is True and q.get('heard') is True and present(q['note']),'Final specialist hold or stale edit')
 if 'caption_cues' in ev:
  require(q.get('caption_cues')==ev['caption_cues'] and q.get('caption_app')==ev['caption_app'],'Review the actual Roman captions and CTA')
 rules.proof(ev)
 rules.final(q,ev['spoken_cues'])
 return fingerprint(q)
def route(name):
 root=p.REQUESTS/safe(name);rows=inspect_rows(name)
 return root,rows
def cast(name,scope):
 root,rows=route(scope.get('writing_request',name))
 from lock_policy import check_current
 if (root/'policy.json').exists():
  require(read(root/'policy.json')==check_current(),'Recheck changed owner direction')
  require(read(root/'script-qc.json')['writer']==foreground_writer(),'The current session writes original dialogue')
 independent(rows,read(root/'script-qc.json'))
 require(scope['purpose']=='preview' and scope['human_approval'] is False and scope['name']==name and scope['ids']==[r['id'] for r in rows] and present(scope['permission']),'Need explicit preview scope')
 path=d.RUN/safe(name);require(not path.exists(),'Existing run')
 items=[dict(id=r['id'],lang=r['lang'],version=r['version'],words=' '.join(r['parts'])) for r in rows]
 casting.assign(items,name,root=d.RUN)
 require(all(x['casting']['hair'] in casting.LONG_HAIR for x in items),'Long hair required')
 require(sum(x['light']=='night' for x in items)==int(len(items)*rules.VISUAL['night_share']+.5),'Check night allocation')
 request=read(root/'request.json')
 b=dict(id=name,app=request['app'],stage='preview-only',limit=rules.SECONDS,items=items,scope=scope,rule_version=fingerprint(rules.RULES))
 if request.get('style')==brand.STYLE:
  b['style']=brand.STYLE
  for x,r in zip(items,rows):x.update(app=b['app'],caption_cues=r['caption_cues'])
 casting.check(b,d.RUN)
 for x in items:
  g=casting.catalog()[x['outfit']]
  require(casting.eligible(g,casting.preferences()) and sha(Path(g['path']))==g['checksum'],'Check garment')
  x.update(wardrobe=casting.describe(x,g))
 from music_rotation import batch_music
 moods=scope.get('music_moods',{})
 require(set(moods)<=set(scope['ids']),'Unknown music assignment')
 needs,plan=batch_music([dict(x,music_mood=moods.get(x['id'])) for x in items],name)
 path.mkdir();save(path/'brief.json',b)
 if plan:save(path/'music-plan.json',plan)
 save(path/'music-needs.json',needs)
 return path
def preview_portrait(proof,job,scope):
 # A styling miss is a hold, even with a previous styling_review record.
 rules.check_portrait(proof)
def packets(name,kind='image'):
 path=d.RUN/safe(name);root,rows=route(read(path/'brief.json')['scope'].get('writing_request',name))
 independent(rows,read(root/'script-qc.json'))
 b=read(path/'brief.json');direction=read(path/'direction.json')
 require(b.get('rule_version')==fingerprint(rules.RULES),'Direction changed since casting. Recheck before spending.')
 require(b.get('limit')==rules.SECONDS and read(root/'request.json')['limit']==rules.SECONDS,'Use a fresh ten-second source plan targeting an eight-second edit')
 require(b['stage']=='preview-only' and direction['agent']==agent(ROLES[2]),'Use preview direction')
 require(len(direction['items'])==len(b['items'])==len(rows),'Incomplete direction')
 if kind=='video':
  proofs=read(path/'approved-stills.json')
  original=read(path/'image'/'results.json')
  still_requests=read(path/'image/reserved.json')['requests']
  require(len(proofs)==len(rows)==len(original),'Verify every start frame')
  jobs={j['index']:j for j in original}
 result=[]
 for i,(r,x,v) in enumerate(zip(rows,b['items'],direction['items'])):
  require(r['id']==x['id']==v['id'] and r['version']==x['version']==v['version'] and x['words']==' '.join(r['parts']),'Stale draft')
  voice=rules.VOICE
  if r.get('app'):
   require(b['app']==r['app']==x['app'] and x['caption_cues']==r['caption_cues'],'Stale CTA or captions')
   voice=brand.voice(voice,b['app'])
  require(v['motion'].endswith(x['words']) and v['motion'].count(x['words'])==1 and rules.STILL in v['still'] and v['camera']==rules.CAMERA and rules.GUIDE in v['motion'] and voice in v['motion'],'Check exact speech and two camera framings')
  require(casting.profile_direction(x) in v['still'],'Include the assigned silhouette in the still prompt')
  if kind=='image':params=rules.request(kind,v['still'])
  else:
   j=jobs[i];proof=proofs[i];rules.provider('image',j,True)
   require(j['status']=='completed' and j['job_id']==proof['job'] and proof['version']==r['version'] and proof['still_digest']==fingerprint(still_requests[i]['params']['prompt']) and proof['still_digest']==fingerprint(v['still']) and present(proof['comparison']) and all(proof.get(k) is True for k in ('distinct','adult','fit','mouth_clear','light','continuity','optical_detail','hands_and_teeth','fabric_edges','light_consistent')),'Still review incomplete')
   preview_portrait(proof,j,b["scope"])
   resolution=b['scope'].get('video_resolution','720p')
   require(resolution in ('720p','1080p'),'Unsupported preview resolution')
   params=rules.request(kind,v['motion'],j['job_id'],resolution)
  result.append(dict(index=i,id=x['id'],version=x['version'],kind=kind,cues=r['parts'],params=params))
 return result
def reserve(path,requests,quotes):
 kind=path.name;rules.select(kind)
 scope=read(path.parent/'brief.json')['scope']
 require(not (path.parent/'reserved.json').exists(),'Previous single-stage preview is retired')
 prior=Decimal(0)
 if kind=='video':
  prior=Decimal(read(path.parent/'image'/'reserved.json')['total'])
 require(len(requests)==len(quotes)>0 and [v['id'] for v in requests]==scope['ids'],'Scope changed')
 total=Decimal(0);refs=set()
 for req,q in zip(requests,quotes):
  rules.validate(kind,req['params']);rules.provider(kind,q)
  require(q['index']==req['index'] and q['digest']==fingerprint(req['params']) and present(q['quote_ref']) and q['quote_ref'] not in refs,'Mismatched quote')
  refs.add(q['quote_ref']);amount=Decimal(str(q['credits_exact']))
  require(amount.is_finite() and 0<=amount<=Decimal(str(scope['per_item'])),'Out of scope quote')
  total+=amount
 require(prior+total<=Decimal(str(scope['cap'])),'Over budget')
 return save(path/'reserved.json',dict(scope=scope,requests=requests,quotes=quotes,total=str(total)))
def bind(path,jobs):
 reserved=read(path/'reserved.json');seen=set()
 for job in jobs:
  rules.provider(path.name,job)
  require(job['index'] in range(len(reserved['requests'])) and job['index'] not in seen,'Invalid job index')
  seen.add(job['index'])
 return save(path/'submitted.json',jobs)
def terminal(path,jobs):
 req=read(path/'reserved.json')['requests'];submitted=read(path/'submitted.json')
 require(len(jobs)==len(submitted)==len(req),'Incomplete results')
 expected={j['index']:j.get('job_id') for j in submitted}
 require(len(set(j['index'] for j in jobs))==len(req),'Repeated result')
 for j in jobs:
  rules.provider(path.name,j,j['status']=='completed')
  require(j.get('job_id')==expected[j['index']] and j['status'] in ('completed','failed','canceled','nsfw','ip_detected','submission_failed'),'Wait for all jobs')
 return save(path/'results.json',jobs)
def report(path,doc):
 require(path.name=='video','Final QC requires video')
 require(doc['agent']==agent(ROLES[3]),'Use the independent final reviewer')
 req=read(path/'reserved.json')['requests'];results=read(path/'results.json')
 checks={x['id']:x for x in doc['reviews']}
 require(len(checks)==len(req)==len(doc['reviews']),'Review all items')
 for j in results:
  r=req[j['index']];v=checks[r['id']]
  require(v['job_id']==j.get('job_id') and v['version']==r['version'] and present(v['note']) and v['decision'] in ('pass','revise','hold'),'Check evidence')
  if v['decision']=='pass':
   rules.final(v,r['cues'])
   require(j['status']=='completed' and v.get('seen') is True and v.get('heard') is True,'Playback evidence missing')
   require(present(v.get('edit_folder')),'Review the edited MP4')
   root=path.parent/safe(v['edit_folder'])/safe(r['id'])
   require((root/'evidence.json').is_file(),'No captioned edit')
   e=read(root/'evidence.json');rules.proof(e)
   require(len(e['phrases'])==len(e['times']) and rules.tokens(' '.join(e['phrases']))==rules.tokens(' '.join(r['cues'])),'Spoken and displayed words differ')
   require(v.get('edit_digest')==fingerprint(e) and e['job']==j['job_id'] and e['version']==v['version'] and sha(root/Path(e['output']).name)==e['sha256'] and e['source']==sha(path/Path(j['file_name']).name),'Wrong cut or changed video')
 return save(path/'preview-qc.json',dict(doc,production_approval=False))
if __name__=='__main__':
 a=argparse.ArgumentParser();a.add_argument('name');a.add_argument('stage',choices=['check','cast','packets','reserve','bind','terminal','report']);a.add_argument('file',nargs='?',type=Path);a.add_argument('--kind',choices=['image','video'],default='image');args=a.parse_args()
 name=safe(args.name);path=d.RUN/name
 if args.stage=='check':
  root,rows=route(name);independent(rows,read(root/'script-qc.json'));print('AI script QC passed')
 elif args.stage=='cast':print(cast(name,read(args.file)))
 else:
  path=path/args.kind;path.mkdir(exist_ok=True)
  if args.stage=='packets':print(save(path/'packets.json',packets(name,args.kind)))
  elif args.stage=='reserve':print(reserve(path,packets(name,args.kind),read(args.file)))
  else:print(dict(bind=bind,terminal=terminal,report=report)[args.stage](path,read(args.file)))
