"""Script-first study, drafting checks and version-bound feedback. No media calls."""
from memory import *
import brain,standard,brand as campaign
import argparse,statistics,datetime
HOME=HERE/'writing'
VERS='round-01'
PARALLEL=['ml','ta','kn','te','hi']
TERMS={'ta':('ஹைமா','வீடியோ கால்'),'te':('హైమా','వీడియో కాల్'),'ml':('ഹൈമ','വീഡിയോ കോൾ'),'kn':('ಹೈಮಾ','ವಿಡಿಯೋ ಕಾಲ್'),'hi':('हायमा','वीडियो कॉल')}
BLOCKS={'ta':0xb80,'te':0xc00,'kn':0xc80,'ml':0xd00,'hi':0x900}
def check(cond,why):
 if not cond:raise ValueError(why)
def refresh_lessons():
 verified=read(HOME/'verified.json')
 snapshot=read(PORTABLE/'CREATIVE AUTOMATION/work/weekly-winners-20261207/source-snapshot.json')
 notes=read(HOME/'notes.json');lessons={k:v for k,*v in manual('lessons.tsv')}
 by_id={};model={}
 for t in snapshot['tabs'][1:]:
  lang=CODES[t['name']];rows=t['head']['values'][3:]+t['rest']['values']
  hashes={r[0]:hashlib.sha256(json.dumps(r,ensure_ascii=False).encode()).hexdigest() for r in rows}
  check(hashes==verified['row_hashes'][t['name']],'Recheck live sheet before updating')
  for no,row in enumerate(rows,4):
   k=row[0];family,move,risk=lessons[k];by_id[k]=dict(lang=lang,row=no,format=row[5],family=family,move=move,risk=risk)
  solo=[r for r in rows if r[5]=='UGC']
  def band(vals):
   q=statistics.quantiles(vals,n=4,method='inclusive')
   return [round(v,1) for v in q]
  model[lang]=dict(count=len(rows),formats=Counter(r[5] for r in rows),ugc_words_quartiles=band([len(r[2].split()) for r in solo]),hook_words_quartiles=band([len(r[1].split()) for r in solo]),question_hooks=sum('?' in r[1] for r in solo),moves=Counter(by_id[r[0]]['family'] for r in rows),voice=notes[lang])
 brain.annotate(by_id,model)
 versions=list(lined(HOME/'variants.jsonl'))
 check(len(versions)==79 and set(r[0] for r in versions)==set(by_id),'ID mismatch')
 # Only the original master contributes to distributions. Other versions are comparison text.
 refs=defaultdict(list)
 for k,regional,roman in versions:
  check(len(regional)==len(roman)==5,'Wrong language layout')
  for lang,a,b in zip(PARALLEL,regional,roman):
   for rep,txt in [('native',a),('roman',b)]:
    if txt.strip():refs[lang].append((k,rep,grams(txt)))
 profile=dict(source=verified['url'],translations=verified['parallel_url'],checked=verified['checked'],translation_file=sha(HOME/'variants.jsonl'),rows=len(by_id),language=model,moves=by_id)
 emit(HOME/'lessons-index.json',dict(profile=profile,refs={k:[[i,t,sorted(g)] for i,t,g in v] for k,v in refs.items()},verified=sha(HOME/'verified.json')))
 return profile,refs
def fit():
 # Ordinary jobs use the verified craft notes and numeric overlap index only.
 record=read(HOME/'lessons-index.json')
 check(record['verified']==sha(HOME/'verified.json'),'Source registry changed. Refresh the lesson index deliberately.')
 return record['profile'],{k:[(i,t,set(g)) for i,t,g in v] for k,v in record['refs'].items()}
def feedback(folder=HOME):
 latest={}
 for f in sorted((folder/'feedback').glob('*.json')):
  for v in read(f)['choices']:latest[v['version']]=v
 return latest
def build(source=HOME/'round-01.txt',round_id=VERS,context=None,app=None):
 profile,refs=fit();catalog=profile['moves'];db=connect();out=[];log=feedback()
 blocked=set()
 for run in read(HOME/'decisions.json')['withdrawn']:
  for r in read(HERE/'runs'/run/'reading.json'):blocked.add(norm(r['words']))
 lines=source.read_text().strip().splitlines()
 check(len(lines)%2==0,'Each script needs a Roman read')
 for raw,roman in zip(lines[::2],lines[1::2]):
  key,src,title,*parts=raw.split('|');lang=key[:2].lower();ids=src.split()
  check(len(parts)==3 and len(ids)==2 and ids[0]!=ids[1] and all(catalog[v]['lang']==lang for v in ids),'Use two distinct regional observations')
  check(all(x.strip() for x in [*parts,roman,title]),'Incomplete draft')
  if app:
   parts,reading=campaign.resolve(parts,roman,app)
   roman=' | '.join(reading)
  whole=' '.join(parts);callpart=2 if app else next((i for i,q in enumerate(parts) if TERMS[lang][0] in q),2);cta=parts[callpart];core=' '.join(q for i,q in enumerate(parts) if i!=callpart);problems=[]
  spoken=standard.tokens(whole)
  if parts[0].startswith(('…','...','[','(')) or not standard.tokens(parts[0]):problems.append('Open on meaningful speech without stage directions')
  if any(a==b for a,b in zip(spoken,spoken[1:])):problems.append('Review adjacent repeat. Preserve intentional regional expressions.')
  for older in log.values():
   if older['lang']==lang and older['decision'] in ('reject','revise') and norm(older['text'])==norm(whole):problems.append('Previously declined wording')
  if norm(whole) in blocked:problems.append('Withdrawn copy')
  brand,call=TERMS[lang]
  if app:brand=app
  if (not app and whole.count(brand)!=1) or whole.count(call)>1:problems.append('Check brand or repeated action')
  if any(not any(BLOCKS[lang]<=ord(c)<BLOCKS[lang]+128 for c in s) for s in parts) or any(lo<=ord(c)<lo+128 for k,lo in BLOCKS.items() if k!=lang for c in whole):problems.append('Language mismatch')
  for earlier in out:
   check(key!=earlier['id'] and title!=earlier['title'],'Repeated ID or idea')
   other=grams(' '.join(q for i,q in enumerate(earlier['parts']) if i!=earlier['callpart']));own=grams(core)
   if len(own&other)>.45*min(len(other),len(own)):problems.append('Similar premise wording to '+earlier['id'])
  scores=[]
  for txt in [whole,core,parts[0]]:
   g=grams(txt)
   if len(g)<6:continue
   hit=compare(db,txt)
   scores.extend(hit)
   if any(r['exact'] or r['coverage']>=.65 or r['similarity']>=.55 for r in hit):problems.append('Review existing wording')
  overlap=[]
  for typ,txt in [('native',core),('native',whole),('roman',roman.replace(' | ',' '))]:
   gs=grams(txt)
   best=max((len(gs&gram)/max(1,len(gs)),k) for k,rep,gram in refs[lang] if rep==typ)
   overlap.append(best)
  if max(overlap)[0]>=.55:problems.append('Close to a translated version')
  targets=profile['language'][lang]
  q1,median,q3=targets['ugc_words_quartiles'];h1,hm,h3=targets['hook_words_quartiles']
  pace='Read for breath' if len(whole.split())>q3 else 'Check that the thought lands' if len(whole.split())<q1 else 'Check pauses'
  if len(parts[0].split())>h3:pace+=' · Opening above the regional upper quartile'
  pace+=' · Speak the hook at once. Link the next thought without a waiting beat. End on one relaxed invitation. Cut setup words if the ending feels squeezed.'
  version=fingerprint([round_id,context,key,title,ids,parts,roman])
  out.append(dict(round=round_id,context=context,id=key,lang=lang,title=title,parts=parts,callpart=callpart,roman=roman,source=ids,version=version,flags=sorted(set(problems)),words=len(whole.split()),pacing=pace,ugc_median=targets['ugc_words_quartiles'][1],status=log.get(version,{}).get('decision','pending'),closest=max(scores,key=lambda x:x['similarity'],default={}),variant_coverage=round(max(overlap)[0],3)))
  if app:out[-1].update(app=app,caption_cues=reading)
 return profile,out
def record(doc,rows,folder=HOME):
 check(rows and doc.get('round')==rows[0]['round'] and doc.get('reviewer','').strip() and doc.get('choices'),'Reviewer and decisions required')
 seen=set();index={x['version']:x for x in rows}
 for v in doc['choices']:
  row=index.get(v['version'])
  check(row and v['id']==row['id'] and row['id'] not in seen,'Duplicate or stale decision')
  seen.add(row['id']);check(v['decision'] in ('keep','revise','reject'),'Unknown decision')
  if v['decision']=='keep':check(not row['flags'],'Resolve wording flags')
  if v['decision']=='revise':check(v.get('note','').strip(),'Add a correction')
  v.update(round=row['round'],context=row['context'],title=row['title'],lang=row['lang'],source=row['source'],text=' '.join(row['parts']))
 dest=folder/'feedback';dest.mkdir(exist_ok=True)
 f=dest/(datetime.datetime.now(datetime.timezone.utc).strftime('%Y%m%dT%H%M%S%f')+'.json')
 with f.open('x') as h:json.dump(doc,h,ensure_ascii=False,indent=2)
 return f
def seeds(lang,count,seed):
 import gate
 plan=brain.plan(fit()[0],lang,count,seed,feedback(),gate.notes(HOME,lang))
 plan['owner_notes']=[]
 for f in sorted((HERE/'runs').glob('*/*/owner.json')):
  o=read(f);b=read(f.parents[1]/'brief.json')
  if any(x['id']==o['id'] and x['lang']==lang for x in b['items']):
   plan['owner_notes'].append({k:o[k] for k in ('run','id','decision','note')})
 return plan
def prepare(name,keys,folder=HOME,rows=None,brief=None):
 from direct import allocate,safe
 import gate
 check(keys and len(keys)==len(set(keys)),'Choose distinct script IDs')
 selected={r['id']:r for r in (build()[1] if rows is None else rows)}
 decisions=feedback(folder);qc=gate.latest(folder)
 scripts=[selected[k] for k in keys]
 for x in scripts:
  key=x['version']
  check(not x['flags'] and decisions.get(key,{}).get('decision')=='keep','Select the exact writing first')
  check(qc.get(key,{}).get('decision')=='pass','Pass regional QC before casting')
  gate.validate(qc[key],x)
  def reuse_of_master(v):
   if not x.get('master') or v not in decisions:return False
   a=decisions[v]
   if '/' not in a['round'] or a['id']!=x['id']:return False
   first,part=a['round'].split('/')
   base=folder/'requests'/first
   prev=read(base/'request.json')
   return (prev.get('master',first)==x['master'] and prev['app']!=x['app']
           and fingerprint(prev)==a['context'] and source_current(a,dict(cues=qc[v]['parts'],roman=qc[v]['roman'],app=prev['app'],caption_cues=qc[v]['roman'].split(' | ')),folder)
           and (base/part/'draft.txt').read_bytes()==(folder/'requests'/x['round']/'draft.txt').read_bytes())
  check(all(norm(qc[key]['event'])!=norm(old['event']) for v,old in qc.items() if v!=key and old['decision']=='pass' and not reuse_of_master(v) and (old['id']!=x['id'] or old.get('round')!=x['round'])),'Repeated approved situation')
 brief=brief or dict(audience='Adult listeners',objective='Invite a one-to-one video conversation',limit=standard.SECONDS)
 custom=brief.get('style')==campaign.STYLE
 if custom:check(all(row.get('app')==brief['app'] for row in scripts),'Different campaign')
 b=allocate(safe(name),brief['app'] if custom else 'Haima',brief['audience'],brief['objective'],dict(Counter(x['lang'] for x in scripts)),brief['limit'],regional=custom)
 if custom:b['style']=campaign.STYLE
 b['stage']='selected-writing';b['mode']='Direction pending'
 grouped=defaultdict(list)
 for row in scripts:grouped[row['lang']].append(row)
 for x in b['items']:
  row=grouped[x['lang']].pop(0);q=qc[row['version']]
  x.update(writing_id=row['id'],writing_version=row['version'],lesson=row['source'][0],family=row['title'],cues=row['parts'],roman=row['roman'],cta=row['parts'][row['callpart']],regional=q,listener=q['listener'],reason=q['reason'],event=q['event'],voice=q['delivery'],critical=q['pronunciation'])
  if custom:x.update(app=b['app'],caption_cues=row['caption_cues'])
  notes={k:v for k,*v in manual('acting.tsv')}
  frame,*actions=notes[row['id']] if row['round']==VERS and row['version'] in read(DATA/'acting-versions.json') else ['','','','']
  if frame:
   x['film'],x['space']=next(v for k,*v in manual('setting.tsv') if k==row['id'])
  x.update(camera=brain.RULES['camera'],first_frame=frame,first=actions[0],change=' '.join(actions[1:]),beats=list(enumerate(actions,1)),cut='Use two framings. Cut once at the turn, preserve continuous speech and add timed regional captions locally.')
 target=folder/(name+'-direction.json')
 with target.open('x') as f:json.dump(b,f,ensure_ascii=False,indent=2)
 return target
def source_current(choice,x,folder):
 round_id=choice['round']
 if round_id==VERS:
  src=folder/'round-01.txt'
 else:
  name,part=round_id.split('/')
  root=folder/'requests'/name
  if not (root/'request.json').exists() or fingerprint(read(root/'request.json'))!=choice['context']:return False
  src=root/part/'draft.txt'
 if not src.is_file():return False
 lines=src.read_text().strip().splitlines()
 matches=[(s,r) for s,r in zip(lines[::2],lines[1::2]) if s.split('|')[0]==choice['id']]
 if len(matches)!=1:return False
 s,r=matches[0];k,ids,title,*parts=s.split('|')
 if 'app' in x or 'caption_cues' in x or (round_id!=VERS and read(root/'request.json').get('style')):
  if round_id==VERS or read(root/'request.json')['app']!=x.get('app'):return False
  parts,reading=campaign.resolve(parts,r,x['app'])
  if x.get('caption_cues')!=reading:return False
  r=' | '.join(reading)
 return ids.split()==choice['source'] and title==choice['title'] and parts==x['cues'] and r==x['roman']
def valid_selection(x,folder=None):
 import gate
 folder=folder or HOME
 key=x.get('writing_version');choice=feedback(folder).get(key,{})
 q=gate.latest(folder).get(key,{})
 if q.get('decision')!='pass' or q!=x.get('regional') or choice.get('decision')!='keep':return False
 return (source_current(choice,x,folder) and choice['id']==x.get('writing_id') and choice['lang']==x.get('lang') and choice['text']==' '.join(x['cues'])
  and x['lesson']==choice['source'][0] and q['parts']==x['cues'] and choice['title']==x['family']
  and x['cta']==q['invitation'] and all(x[a]==q[b] for a,b in [('event','event'),('reason','reason'),('voice','delivery'),('listener','listener'),('critical','pronunciation')])
  and fingerprint([choice['round'],choice['context'],choice['id'],choice['title'],choice['source'],x['cues'],x['roman']])==key)
def publish():
 profile,rows=build()
 emit(HOME/'profile.json',profile);emit(HOME/'scripts.json',rows)
 import gate
 emit(HOME/'regional-form.json',gate.form(rows))
 gate.publish(HERE,profile,rows,HOME)
 print([(r['id'],r['flags']) for r in rows]);print({k:v['ugc_words_quartiles'] for k,v in profile['language'].items()})
 if (HERE/'tools/writing.html').exists():
  page=(HERE/'tools/writing.html').read_text().replace('/*DATA*/',json.dumps(dict(round=VERS,rows=rows,profile=profile,langs=LANG),ensure_ascii=False).replace('<','\\u003c'))
  (HERE/'Writing.html').write_text(page)
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--record',type=Path);p.add_argument('--plan',nargs=3,metavar=('LANG','COUNT','NAME'));p.add_argument('--prepare',nargs='+');args=p.parse_args()
 if args.record:print(record(read(args.record),build()[1]))
 if args.prepare:print(prepare(args.prepare[0],args.prepare[1:]))
 if args.plan:
  lang,n,name=args.plan
  check(re.fullmatch('[A-Za-z0-9_-]+',name),'Invalid brief name')
  plan=seeds(lang,int(n),name)
  with (HOME/(name+'.json')).open('x') as f:json.dump(plan,f,ensure_ascii=False,indent=2)
 publish()
