"""Run only offline. All reviewers, permissions, jobs and media below are test doubles."""
from memory import *
import direct as d,writer as w,production as p,gate,delivery as y,finish,brain
from unittest.mock import patch
from check import fails
from copy import deepcopy
def test(root):
 home=root/'writing';home.mkdir();runs=root/'runs';runs.mkdir()
 profile,rows=w.build();x=rows[0]
 (home/'round-01.txt').write_bytes((w.HOME/'round-01.txt').read_bytes())
 metrics=dict(test='Local fixture only. No human or provider results.',master=len(profile['moves']),formats=Counter(x['format'] for x in profile['moves'].values()),round=len(rows))
 with patch.object(p,'REQUESTS',home/'requests'):
  path=p.start('volume','Adults','Test only',{'ta':1000})
  plans=list(path.glob('*/plan.json'));cards=[r for f in plans for r in read(f)['cards']]
  assert len(plans)==40 and len({r['id'] for r in cards})==1000 and p.status('volume')=={'unwritten or unchecked':1000}
  assert all(len(set(r['source']))==2 and all(k.startswith('TAM-') for k in r['source']) for r in cards)
  assert len({fingerprint(x['exercise']) for x in cards})==1000
  metrics.update(distinct_exercises=1000,tamil_slots=len(cards),batches=len(plans),distinct_source_pairs=len(set(tuple(r['source']) for r in cards)))
  fails(lambda:p.start('volume','Adults','Test only',{'ta':10}))
  fails(lambda:p.batch('volume','ta-001'))
  path=p.start('pilot','Adults','Test only',{'ml':1,'te':1})
  base=path/'te-001';slot=read(base/'plan.json')['cards'][0]
  (base/'draft.txt').write_text('|'.join([slot['id'],' '.join(slot['source']),'Copy test',*rows[3]['parts']])+'\n'+rows[3]['roman'])
  assert p.review('pilot','te-001').exists() and p.status('pilot')['wording hold']==1
  print('PASS planning, batch persistence and repeat holds',flush=True)
 with tempfile.TemporaryDirectory() as testdir,patch.object(d,'RUN',Path(testdir)),patch.object(w,'HOME',Path(testdir)):
  tmp=Path(testdir);(tmp/'round-01.txt').write_bytes((home/'round-01.txt').read_bytes())
  w.record(dict(round=w.VERS,reviewer='TEST',choices=[dict(id=r['id'],version=r['version'],decision='keep',note='') for r in rows]),rows,tmp)
  checks=gate.form(rows)
  for review in checks['reviews']:
   review.update(dict.fromkeys(gate.FIELDS,'TEST'));review.update(dict.fromkeys(gate.FLAGS,True))
   review.update(event=review['id'],decision='pass',timing_source='stopwatch',seconds=7)
  gate.submit(checks,rows,tmp)
  brief=read(w.prepare('all-tests',[r['id'] for r in rows],tmp,rows))
  path=gate.compile_run(brief);cards=read(path/'direction.json')
  assert len(cards)==15 and all(not c['issues'] and c['motion'].endswith(c['words']) for c in cards)
  metrics['fixture_directions']=len(cards)
 with patch.object(d,'RUN',runs),patch.object(w,'HOME',home):
  choice=dict(id=x['id'],version=x['version'],decision='keep',note='fixture')
  doc=dict(round=w.VERS,reviewer='TEST',choices=[choice])
  w.record(doc,rows,home)
  assert brain.plan(profile,'ta',2,'demo',w.feedback(home),[])['preference_weights'][x['source'][0]]>.5
  fails(lambda:w.prepare('demo',[x['id']],home,rows))
  form=gate.form([x]);q=form['reviews'][0]
  q.update(dict.fromkeys(gate.FIELDS,'TEST'));q.update(dict.fromkeys(gate.FLAGS,True))
  q.update(decision='pass',seconds=7,timing_source='synthetic')
  fails(lambda:gate.submit(form,rows,home));q['timing_source']='stopwatch'
  gate.submit(form,rows,home)
  b=read(w.prepare('demo',[x['id']],home,rows));item=b['items'][0];key=item['id']
  assert item['film']=='34' and item['space']
  item['space']='';fails(lambda:gate.compile_run(b))
  item.update(space='TEST room')
  path=gate.compile_run(b);card=read(path/'direction.json')[0]
  assert card['motion'].endswith(' '.join(x['parts'])) and 'Cue 3.' in card['motion']
  order=read(path/'order-form.json')
  fails(lambda:y.preflight(path,key,order,'image'))
  order.update(product_evidence='fixture',owner_receipt='fixture',brand_confirmation='fixture')
  fails(lambda:y.preflight(path,key,order,'video'))
  raw=root/'tone.mp4';png=root/'test.png'
  finish.run(['-f','lavfi','-i','color=c=navy:s=360x640:r=24:d=10','-f','lavfi','-i','sine=frequency=500:duration=10','-c:v','libx264','-pix_fmt','yuv420p','-c:a','aac',raw])
  finish.run(['-i',raw,'-frames:v','1',png])
  fails(lambda:y.preflight(path,key,order,'image','auto'))
  def media(kind,order,src):
   quote=read(y.preflight(path,key,order,kind));params=quote['packet']['params']
   if kind=='video':
    assert params['medias']==[dict(role='start_image',value='TESTimage')] and params['duration']==10 and params['model']=='gemini_omni_flash_1_2'
   assert params['model']==y.rules.MODELS[kind]
   fails(lambda:y.reserve(path,key,kind,quote))
   quote.update(live_schema_checked=True,authorization='TEST',estimate_receipt='TEST',credits=1,approved_cap=0)
   fails(lambda:y.reserve(path,key,kind,quote));quote['approved_cap']=1
   fails(lambda:y.reserve(path,key,kind,dict(quote,adjustments={'params.model':{'used':'seedance_2_5'}})))
   y.reserve(path,key,kind,quote);fails(lambda:y.reserve(path,key,kind,quote))
   job='TEST'+kind;y.bind(path,key,kind,job)
   rec=dict(model=params['model'],job=job,file=str(src),sha256=sha(src),status='completed',provider_receipt='TEST',settings_verified=True)
   fails(lambda:y.receive(path,key,kind,dict(rec,job='other')))
   fails(lambda:y.receive(path,key,kind,dict(rec,model='auto')))
   return read(y.receive(path,key,kind,rec))
  video=media('image',order,png)
  fails(lambda:y.preflight(path,key,video,'video'))
  assert d.continuity.board(runs,video).is_file()
  proof=video['stills'][key];proof.update(reviewer='TEST',comparison='TEST',visible_detail='TEST')
  for k,v in proof.items():
   if v is False:proof[k]=True
  assert y.packet(path,key,video,'video','gemini_omni_flash_1_2')['params']['mode']=='image-to-video'
  s=media('video',video,raw)
  s.update(heard_by='TEST',clean_text_free=True,times=[[0,3],[3,5],[5,8]],out=8,transcript='changed')
  fails(lambda:y.edit(path,key,s));s['transcript']=card['words']
  fails(lambda:y.edit(path,key,s))
  s.update(heard_cues=item['cues'],pronunciation_ok=True,brand_ok=True,clean_ending=True,no_extra_speech=True,pronunciation_note='fixture')
  fails(lambda:y.edit(path,key,dict(s,pronunciation_ok=False)))
  fails(lambda:y.edit(path,key,dict(s,heard_cues=item['cues'][:-1])))
  fails(lambda:y.edit(path,key,dict(s,job='other')))
  f=y.edit(path,key,s);cut=f.parent;attempt=s['attempt'];r=read(f)
  metrics['decoded_frames']={k:v['frames'] for k,v in read(cut/'evidence.json')['pictures'].items()}
  assert metrics['decoded_frames']=={'portrait':192}
  assert not (cut/'square.mp4').exists() and not (cut/'wide.mp4').exists()
  # A synthetic QA record exercises the gate only inside this temporary test.
  from controller import agent, ROLES
  fails(lambda:y.playback(path,key,attempt))
  feedback=read(cut/'final-qc-form.json')
  feedback.update(dict.fromkeys([*d.rules.EDIT_FLAGS,*d.rules.PLAYBACK_CHECKS],True))
  feedback.update(agent=agent(ROLES[3]),decision='pass',seen=True,heard=True,note='TEST ONLY',
      heard_cues=item['cues'],pronunciation_ok=True,brand_ok=True,clean_ending=True,
      no_extra_speech=True,pronunciation_note='fixture',two_framings=True,caption_match=True,
      lip_sync=True,styling_note='synthetic fixture')
  emit(cut/'final-qc.json',feedback)
  r.update(editor='TEST',playback_notes='TEST',**dict.fromkeys(finish.checks,True));emit(f,r)
  fails(lambda:y.playback(path,key,attempt));r['editor']='OTHER TEST';emit(f,r)
  o=read(y.owner_form(path,key,attempt));fails(lambda:y.owner(path,key,o))
  o.update(owner='TEST',note='TEST',decision='approve',receipt='TEST')
  fails(lambda:y.owner(path,key,dict(o,evidence='stale')))
  y.owner(path,key,o);assert y.verify(path,key,attempt).startswith('OWNER APPROVED')
  out=cut/'portrait.mp4';prev=out.read_bytes();out.write_bytes(b'changed')
  fails(lambda:y.verify(path,key,attempt));out.write_bytes(prev)
  draft=home/'round-01.txt';original=draft.read_text()
  draft.write_text(original.replace(x['parts'][0],'changed'))
  fails(lambda:y.verify(path,key,attempt));draft.write_text(original)
  q.update(decision='revise',phrase=x['parts'][0],replacement='fixture')
  gate.submit(form,rows,home);fails(lambda:y.verify(path,key,attempt))
  assert gate.notes(home,'ta')[0]['replacement']=='fixture'
  print('PASS regional lock, provider gates, duplicate prevention, transcript, real FFmpeg edit, independent QC, exact approval and revocation')
 return metrics
if __name__=='__main__':
 with tempfile.TemporaryDirectory() as tmp:result=test(Path(tmp))
 print(result);emit(HERE/'production-test.json',result)
