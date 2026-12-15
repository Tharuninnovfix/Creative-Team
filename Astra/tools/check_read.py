"""Test disposable feedback. No reviewer entries created in a real pilot."""
import direct as d,casting
from memory import *
from copy import deepcopy
from unittest.mock import patch
from check import fails
def run():
 b=read(HERE/'runs/rehearsal-01/brief.json')
 saved=read(HERE/'runs/rehearsal-01/direction.json')
 assert all(p['state']=='READ ALOUD' and p['motion'].endswith(p['words']) for p in saved)
 assert all(p['still'].count(x['first_frame'])==1 for x,p in zip(b['items'],saved))
 with tempfile.TemporaryDirectory() as temp, patch.object(d,'RUN',Path(temp)),patch.object(d,'active',lambda p:None), patch.object(casting,'HERE',Path(temp)):
  orig=Path(temp)/'first-reads';orig.mkdir()
  emit(orig/'brief.json',read(HERE/'runs/first-reads/brief.json'))
  # Replay the historical fixture with its original lighting and fit, then
  # check the same inputs against today's direction without rewriting history.
  old=read(DATA/'style-notes.json')['owner']
  with patch.object(casting,'BASE','Original clearly adult Indian woman. Softly curvy with a fuller bust and hips, natural waist and realistic proportions.'),patch.object(casting,'FIT',old['styling']),patch.object(casting,'LIGHT',dict(day='Soft daylight with believable shadow and no beauty filter.',night='Dim surroundings with soft side light on her face and enough separation to see the garment edges.')):
   assert d.make(b)==saved
  path=d.create(b)
  assert all('cool-neutral' in row['style'].lower() and 'natural cleavage' in row['style'] for row in read(path/'direction.json'))
  form=read(path/'review-form.json');r=form['reviews'][0]
  phrase=b['items'][0]['cues'][1]
  r.update(decision='revise',language_editor='TEST',note='Test only',phrase=phrase,replacement='test')
  d.record(path,form);assert d.latest(path)['TA01',r['version']]['phrase']==phrase
  v=deepcopy(b);v['id']='new-test';assert d.make(v)[0]['state']=='HOLD'
  r.update(decision='pass',phrase='',replacement='',meaning='test',seconds=6,register=True,claims=True,one_action=True,natural=True,parity=True,source_rights=True)
  fails(lambda:d.record(path,form))
  r.update(timing_source='synthetic',brand_heard=True,human_read=True)
  fails(lambda:d.record(path,form))
  r['timing_source']='stopwatch';d.record(path,form)
  order=dict(run=b['id'],product_evidence='test',owner_receipt='test',versions={'TA01':r['version']})
  fails(lambda:d.package(path,order))
  order.update(campaign_spelling='Haima',store_display='Hima',brand_confirmation='test')
  assert 'motion' not in d.package(path,order)['items'][0]
  changed=deepcopy(b);changed['items'][0]['first_frame']='Different opening';emit(path/'brief.json',changed)
  fails(lambda:d.package(path,order))
  bad=deepcopy(b);bad['items'][0]['beats'][-1][0]=8;assert d.make(bad)[0]['state']=='HOLD'
  bad=deepcopy(b);bad['items'][0]['cues'][-2]='பேச';bad['items'][0]['cta']=' '.join(bad['items'][0]['cues'][-2:]);assert d.make(bad)[0]['state']=='HOLD'
 print('PASS · exact correction retained, scope and timing, synthetic pass blocked, naming, still changes, cue boundaries, brand invitation')
if __name__=='__main__':run()
