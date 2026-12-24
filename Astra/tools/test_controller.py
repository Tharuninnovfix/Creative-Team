"""No live calls. Simulate a full preview, fail closed on invalid handoffs."""
from controller import *
from check import fails
from copy import deepcopy
def run():
 portrait=dict.fromkeys(rules.PORTRAIT_CHECKS,True)
 rules.check_portrait(portrait)
 for key in rules.PORTRAIT_CHECKS:
  fails(lambda:rules.check_portrait({k:v for k,v in portrait.items() if k!=key}))
  fails(lambda:rules.check_portrait(dict(portrait,**{key:False})))
 packet=rules.request('video','test','image')
 assert packet['duration']==rules.RULES['duration_seconds']==10
 assert rules.EDIT_TARGET_SECONDS==rules.RULES['edit_target_seconds']==8
 for invalid in (8,9,11):fails(lambda:rules.validate('video',dict(packet,duration=invalid)))
 assert len(set(agent(role)['instructions'] for role in ROLES))==4
 rows=[dict(id='TA01',flags=[],version='v1')]
 doc=dict(writer=agent(ROLES[0]),reviewer=agent(ROLES[1]),reviews=[dict(id='TA01',version='v1',note='fixture',decision='pass')])
 independent(rows,doc)
 fails(lambda:independent(rows,dict(doc,reviewer=doc['writer'])))
 fails(lambda:independent([dict(rows[0],version='v2')],doc))
 fails(lambda:independent([dict(rows[0],flags=['repeat'])],doc))
 with tempfile.TemporaryDirectory() as temp:
  path=Path(temp)
  save(path/'script-qc.json',doc)
  evidence=production_clearance(path,rows,['TA01'])
  b=dict(items=[dict(writing_id='TA01',writing_version='v1')],agents=dict(writing=evidence,direction=agent(ROLES[2]),director_note=''))
  fails(lambda:approve_direction(b))
  b['agents']['director_note']='fixture';approve_direction(b)
  ev=dict(fixture=1,energy=dict(first_ms=50,longest_low_ms=160,tail_ms=90),spoken_cues=['hello'],seconds=8,caption_pixels=[dict(frame=n,bright=500,dark=500) for n in (0,96)],quiet_over_210ms=[],times=[[0,8]]);fails(lambda:check_screen(path,ev))
  save(path/'final-qc.json',dict(agent=agent(ROLES[3]),evidence=fingerprint(ev),decision='pass',seen=True,heard=True,note='fixture',heard_cues=['hello'],brand_ok=True,clean_ending=True,no_extra_speech=True,pronunciation_note='fixture',pronunciation_ok=True,two_framings=True,caption_match=True,lip_sync=True,styling_note='test only',**dict.fromkeys([*rules.EDIT_FLAGS,*rules.PLAYBACK_CHECKS],True)))
  fails(lambda:rules.proof(dict(ev,caption_pixels=ev['caption_pixels'][:1])))
  fails(lambda:rules.proof(dict(ev,quiet_over_210ms=[[0,.65]])))
  for length in (8,9,10):rules.proof(dict(ev,seconds=length,times=[[0,length]]))
  fails(lambda:rules.proof(dict(ev,seconds=10.1,times=[[0,10.1]])))
  assert check_screen(path,ev);fails(lambda:check_screen(path,{'fixture':2}))
  req=[dict(index=i,id=lang,params=rules.request('video',lang,'image'+lang),version=lang,cues=['hello']) for i,lang in enumerate(LANG)]
  scope=dict(ids=list(LANG),cap=160,per_item=30)
  save(path/'brief.json',dict(stage='preview-only',scope=scope))
  fails(lambda:d.active(path))
  (path/'image').mkdir();save(path/'image'/'reserved.json',dict(total='10'))
  path=path/'video';path.mkdir()
  quotes=[dict(index=r['index'],quote_ref=r['id'],digest=fingerprint(r['params']),credits_exact=30) for r in req]
  bad=deepcopy(quotes);bad[-1]['credits_exact']=31
  fails(lambda:reserve(path,req,bad))
  bad=deepcopy(quotes);bad[1]['quote_ref']=bad[0]['quote_ref']
  fails(lambda:reserve(path,req,bad))
  fails(lambda:reserve(path,req,quotes[::-1]))
  reserve(path,req,quotes);fails(lambda:reserve(path,req,quotes))
  jobs=[dict(index=i,job_id='test'+lang,status='queued') for i,lang in enumerate(LANG)]
  bind(path,jobs);fails(lambda:bind(path,jobs))
  fails(lambda:terminal(path,jobs))
  fails(lambda:terminal(path,[dict(j,status='completed',model='seedance_2_5') for j in jobs]))
  terminal(path,[dict(j,status='completed',model=rules.MODELS['video']) for j in jobs])
  proof=dict(agent=agent(ROLES[3]),reviews=[dict(id=r['id'],version=r['version'],job_id=j['job_id'],decision='pass',note='test') for r,j in zip(req,jobs)])
  fails(lambda:report(path,proof))
  for r in proof['reviews']:r.update(decision='hold')
  assert not read(report(path,proof))['production_approval']
 print('PASS four roles, rejected self-review and stale versions, spend cap, duplicate submissions, job and QC boundaries')
if __name__=='__main__':run()
