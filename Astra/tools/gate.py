"""Creative rationale and exact regional read. Exports are blank until a reviewer speaks."""
from memory import *
from direct import require,present,SPEECH
import datetime,standard
FLAGS='register claims one_action natural parity source_rights brand_heard human_read fresh_premise hook_pays_off meaningful_first_word continuous_delivery no_unplanned_repeat unhurried_invitation'.split()
FIELDS='event listener reason delivery pronunciation meaning language_editor note'.split()
def form(rows,limit=standard.SECONDS):
 return dict(instructions='Explain the moment, the listener and why they want to talk. Check the final invitation at normal playback speed. Start with the hook on frame one. Carry a single thought across cue boundaries without waiting. Read the exact three lines aloud, time them, and record the actual result. Aim for about eight seconds and retain natural reads up to ten seconds. Return only reviewed items or leave the rest pending.',
  reviews=[dict(round=x['round'],id=x['id'],version=x['version'],lang=x['lang'],parts=x['parts'],roman=x['roman'],invitation=x['parts'][x['callpart']],limit=limit,check=SPEECH[x['lang']],decision='pending',seconds=None,timing_source='',phrase='',replacement='',**dict.fromkeys(FIELDS,''),**dict.fromkeys(FLAGS,False)) for x in rows])
def latest(folder):
 f=folder/'native.jsonl'
 return {q['version']:q for q in lined(f)} if f.exists() else {}
def notes(folder,lang):
 return [{k:q[k] for k in ['id','decision','note','phrase','replacement']} for q in latest(folder).values() if q['lang']==lang and q['decision']!='pass']
def validate(q,x,limit=standard.SECONDS):
 require(q['decision'] in ('pass','revise','reject') and present(q['language_editor']) and present(q['note']),'Need named reviewer, decision and reason')
 expected=form([x],limit)['reviews'][0]
 require(all(q[k]==expected[k] for k in ('round','id','version','lang','parts','roman','invitation','limit')),'Review text or scope changed')
 if q['phrase']:require(q['phrase'] in ' '.join(x['parts']),'Quote the actual phrase')
 if q['replacement']:require(q['phrase'] and q['decision']!='pass','Correct a quoted phrase before passing')
 if q['decision']=='pass':
  require(not x['flags'] and all(q.get(k) is True for k in FLAGS) and all(present(q.get(k)) for k in FIELDS),'Missing creative rationale or regional check')
  require(q['timing_source'] in ('stopwatch','manual human read','human audio file') and type(q['seconds']) in (float,int) and 0<q['seconds']<=limit,'Need an actual timed human delivery within the limit')
def submit(doc,rows,folder):
 from writer import feedback
 choices=feedback(folder);current={x['version']:x for x in rows};add={}
 for q in doc['reviews']:
  if q['decision']=='pending':continue
  v=q['version'];require(v in current and v not in add,'Stale or duplicate review')
  validate(q,current[v])
  if q['decision']=='pass':require(choices.get(v,{}).get('decision')=='keep','Select writing first')
  add[v]=dict(q,at=datetime.datetime.now(datetime.timezone.utc).isoformat())
 require(add,'No decisions')
 with (folder/'native.jsonl').open('a') as f:
  for q in add.values():f.write(json.dumps(q,ensure_ascii=False)+'\n')
def compile_run(b):
 import direct as d
 require(b['stage']=='selected-writing' and b['limit']==standard.SECONDS and (norm(b['app'])=='haima' or (b.get('style') and all(x.get('app')==b['app'] for x in b['items']))),'Check scope')
 cards=d.make(b)
 require(all(not x['issues'] for x in cards),str([(x['id'],x['issues']) for x in cards if x['issues']]))
 path=d.create(b)
 reviews=[]
 for x,c in zip(b['items'],cards):
  q=x['regional']
  reviews.append(dict(q,id=x['id'],version=c['version'],writing_version=q['version']))
 d.record(path,dict(run=b['id'],reviews=reviews))
 emit(path/'order-form.json',dict(run=b['id'],versions={x['id']:x['version'] for x in cards},product_evidence='',owner_receipt='',campaign_spelling=b['app'],store_display=b['app'] if b.get('style') else 'Hima',brand_confirmation=''))
 return path
def publish(base,profile,rows,home):
 log=latest(home)
 snapshot=[dict(x,native=log.get(x['version'],{}).get('decision','pending')) for x in rows]
 data=dict(rows=snapshot,form=form(rows),profile=profile,langs=LANG,test=(HERE/'production-test.json').exists())
 page=(HERE/'tools/production.html').read_text().replace('/*DATA*/',json.dumps(data,ensure_ascii=False).replace('<','\\u003c'))
 if rows and rows[0].get('app'):
  from html import escape
  page=page.replace('Haima</b>',escape(rows[0]['app'])+'</b>',1).replace('free local native captions','timed Roman captions')
 if base!=HERE:page=page.replace('href="README.md"','href="../../../../README.md"')
 (base/'Production.html').write_text(page)
