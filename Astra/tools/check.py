"""Offline regression tests using temporary review records."""
import direct as d,casting,finish
from memory import *
from copy import deepcopy
from unittest.mock import patch
def fails(fn):
 try:fn()
 except (ValueError,FileExistsError):return
 raise AssertionError('Should have blocked the operation')
def run():
 with tempfile.TemporaryDirectory() as temp,patch.object(d,'RUN',Path(temp)),patch.object(d,'active',lambda p:None),patch.object(casting,'HERE',Path(temp)):
  refs=casting.catalog()
  assert Counter(r['state'] for r in refs.values())=={'selected':65,'suggested':20}
  assert all(sha(Path(g['path']))==g['checksum'] for g in refs.values())
  a=d.allocate('tamil-30','Haima','Adults','Evening',{'ta':30})
  ix=a['items'];assert len({x['outfit'] for x in ix})==len({x['cast'] for x in ix})==30
  assert all(x['casting']['hair'] in casting.LONG_HAIR for x in ix)
  assert sum(x['outfit'] in casting.PREFERRED_CUTS for x in ix)>len(ix)//2
  assert casting.PREFERRED_CUTS <= {k for k,g in refs.items() if casting.eligible(g,{}) and k not in casting.NOTES['design_choices']['held_from_automatic_rotation']}
  assert d.rules.VISUAL['neckline']['preference'] in d.rules.STILL and d.rules.VISUAL['neckline']['preference'] in casting.FIT
  assert d.rules.VISUAL['neckline']['motion'] in d.rules.GUIDE
  assert 'natural_cleavage_and_secure_opaque_fit_both_crops' in d.rules.PORTRAIT_CHECKS
  assert sum(x['age']<=25 for x in ix)==18 and sum(x['light']=='night' for x in ix)==20
  assert all(refs[x['outfit']]['when'] in ['any',x['light']] and refs[x['outfit']]['state']=='selected' for x in ix)
  assert all(z['state']=='WRITE' for z in d.make(a))
  b=read(HERE/'runs/first-reads/brief.json')
  # Adapt only the in-memory pre-profile test fixture to the current casting gate.
  fails(lambda:d.make(b))
  for i,item in enumerate(b['items']):item['casting']['profile']=casting.STYLE['rotation'][i%10]
  base=d.make(b);assert all(p['state']=='READ ALOUD' for p in base)
  z=deepcopy(b);z['items'][0].update(outfit='R035',light='day');assert d.make(z)[0]['state']=='HOLD'
  z['items'][0].update(outfit='S031');assert d.make(z)[0]['state']=='HOLD'
  pref=Path(temp)/'p.json';emit(pref,dict(scope='Haima wardrobe only',reviewer='test',choices=[dict(id='S031',decision='include',checksum=refs['S031']['checksum'])]))
  casting.import_feedback(pref);assert d.make(z)[0]['state']=='READ ALOUD'
  p=d.create(b);fails(lambda:d.create(b));r=read(p/'review-form.json');t=r['reviews'][0]
  t.update(decision='pass',language_editor='test',meaning='test',note='test',seconds=11,register=True,claims=True,one_action=True,natural=True,parity=True,source_rights=True)
  fails(lambda:d.record(p,r));t['seconds']=9;d.record(p,r)
  order=dict(run=b['id'],product_evidence='fixture',owner_receipt='fixture',versions={'TA01':base[0]['version']})
  assert 'motion' not in d.package(p,order)['items'][0]
  for key,val in [('outfit','R004'),('cast','Changed'),('cues',['நான்']+b['items'][0]['cues'])]:
   v=deepcopy(b);v['items'][0][key]=val;emit(p/'brief.json',v);fails(lambda:d.package(p,order))
  emit(p/'brief.json',b)
  g=refs['R027'];proof=dict(version=t['version'],reviewer='fixture',visible_detail='fixture',file=g['path'],sha256=g['checksum'],adult=True,distinct=True,fit=True,light=True,face_readable=True,scene=True,continuity=True,rights=True)
  fails(lambda:d.package(p,dict(order,stills={'TA01':proof})))
  t.update(decision='revise',phrase=b['items'][0]['cues'][0],replacement='test');d.record(p,r)
  fails(lambda:d.package(p,order));assert d.make(dict(b,id='new',revision_of=b['id']))[0]['state']=='HOLD'
  v=deepcopy(b);v['id']='other'
  fails(lambda:d.make(v))
  for x in v['items']:x['casting']['origin']='other'
  fails(lambda:d.make(v))
  import continuity
  def still(path):return dict(file=str(path),sha256=sha(path))
  fixture=Path(temp)/'review.webp';fixture.write_bytes(b'placeholder')
  copy=dict(run='first-reads',versions={'TA01':'test'},stills={'TA01':still(fixture)})
  assert continuity.board(Path(temp),copy).exists()
  dup=deepcopy(copy);dup['versions']['XX']='other';dup['stills']['XX']=still(fixture)
  fails(lambda:continuity.verify_files(Path(temp),dup))
  emit(p/'handoff-test.json',dict(authorization=copy))
  fails(lambda:continuity.verify_files(Path(temp),dict(copy,run='new')))
  copy['stills']['TA01']=still(HERE/'references/C0001.webp')
  fails(lambda:continuity.verify_files(Path(temp),copy))
  src=PORTABLE/'CREATIVE AUTOMATION/work/weekly-winners-20261207/source-snapshot.json'
  line=read(src)['tabs'][1]['head']['values'][3][2]
  assert compare(connect(),line)[0]['exact'] and compare(connect(),line+'! extra')[0]['coverage']>.65
  fails(lambda:finish.subtitles(b['items'][0],[[0,1]]*5,10))
  print('PASS · source hashes, allocation, eligibility, review, stale versions, overlap and timing')
if __name__=='__main__':run()
