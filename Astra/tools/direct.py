"""Single-session batch planning, writing checks, directing and review records."""
import argparse,sys,datetime,shutil
from memory import *
import standard as rules
import casting,continuity,brand
RUN=HERE/'runs'
BLOCK={'ta':0xb80,'te':0xc00,'kn':0xc80,'ml':0xd00,'hi':0x900}
SPEECH={'ta':'Respectful or familiar Tamil. Match both Tamil and Roman readings aloud. Check long vowels and the last verb.',
 'te':'Pick nuvvu or meeru and keep the related verb endings. Check the length of the last question.',
 'kn':'Check the address and verb ending together. Preserve natural Kannada contractions. Read every borrowed word in context.',
 'ml':'Pick the listener relationship first. Read the connected sounds between words and leave room for the last syllable.',
 'hi':'Keep tum or aap consistent. Check agreement with the actual speaker, especially when quoting another voice.'}
FIELDS='family event listener reason voice cast space first change cut critical'.split()
def require(cond,msg):
 if not cond:raise ValueError(msg)
def safe(s):
 require(isinstance(s,str) and re.fullmatch('[a-zA-Z0-9_-]{1,64}',s),'Invalid identifier');return s
def present(s):return isinstance(s,str) and bool(s.strip())
def choose(db,kind,key):
 require(kind in ('film','lesson','wardrobe'),'Unknown asset type')
 r=db.execute('select * from '+kind+' where id=?',(key,)).fetchone()
 require(r is not None,'Unknown '+kind+' ID '+str(key))
 result=dict(r)
 if 'path' in result:result['path']=str(asset_path(result['path']))
 return result
def allocate(name,app,audience,objective,split,seconds=rules.SECONDS,regional=False):
 require(all(present(s) for s in (app,audience,objective)) and 0<seconds<=120,'Check brief')
 db=connect();items=[];uses=Counter()
 for lang,n in split.items():
  require(lang in LANG and type(n)==int and 0<n<=1000,'Invalid split')
  choices=[dict(r) for r in db.execute('select * from lesson where locale=?',(lang,))]
  films=[dict(r) for r in db.execute("select * from film where locale=? and id!='63'",(lang,))]
  for i in range(1,n+1):
   slot=lang.upper()+str(i).zfill(2)
   def rank(r):
    match=len(set(re.findall('[a-z]{4,}',objective.lower()))&set(re.findall('[a-z]{4,}',r['move'].lower())))
    return (uses[lang,r['id']],uses[r['family']],-match,fingerprint([name,slot,r['id']]))
   l=min(choices,key=rank);f=min(films,key=rank)
   for r in (l,f):uses[lang,r['id']]+=1;uses[r['family']]+=1
   items.append(dict(id=slot,lang=lang,lesson=l['id'],film=f['id'],outfit='',cues=[],roman='',cta='',**dict.fromkeys(FIELDS,'')))
 require(items,'Empty brief')
 if regional or norm(app) in ('haima','hima'):casting.assign(items,name,root=RUN)
 return dict(id=safe(name),app=app,audience=audience,objective=objective,limit=seconds,split=split,mode='planning',items=items)
def lesson_pack(db,x):
 lang=x['lang'];l=choose(db,'lesson',x['lesson']);f=choose(db,'film',x['film'])
 require(lang in LANG and l['locale']==f['locale']==lang,'Wrong language reference')
 return dict(study=l,clip=f,voice_check=SPEECH[lang])
def corrections(b,lang):
 notes=[]
 for path in sorted(RUN.glob('*/decisions.jsonl')):
  for r in latest(path.parent).values():
   if r['scope']==[b['app'],lang,b['objective']] and r['decision'] in ('revise','reject') and r.get('phrase'):
    notes.append(dict(phrase=r['phrase'],suggestion=r.get('replacement',''),reason=r['note'],source=path.parent.name))
 return notes
def make(b):
 db=connect();safe(b['id']);items=b['items']
 require(items and len({safe(x['id']) for x in items})==len(items),'Missing or repeated IDs')
 casting.check(b,RUN)
 counts=Counter(x['lang'] for x in items)
 require(counts==b['split'] and all(type(n)==int and n>0 for n in b['split'].values()),'Count mismatch')
 require(0<b['limit']<=120 and all(present(b[k]) for k in ('app','audience','objective')),'Invalid brief')
 refs=casting.catalog();prefs=casting.preferences();haima=b.get('style')==brand.STYLE or norm(b['app']) in ('haima','hima')
 detail=[];seen=defaultdict(list);batchkeys={}
 for x in items:
  p=lesson_pack(db,x);s=x['id'];lang=x['lang']
  issues=[];p.update(id=s,lang=lang,issues=issues)
  detail.append(p)
  p['prior_notes']=corrections(b,lang)
  if haima:
   g=refs[x['outfit']];garment=choose(db,'wardrobe',x['outfit'])
   require(garment['checksum']==g['checksum'] and sha(Path(g['path']))==g['checksum'],'Changed wardrobe asset')
   if not casting.eligible(g,prefs):issues.append('Wardrobe needs selection')
   if g['when'] not in ('any',x['light']):issues.append('Wardrobe and lighting disagree')
   style=casting.describe(x,g);p.update(look=garment,style=style,observation=casting.guidance(x),tailoring=casting.treatment(x,g))
  else:
   garment=None;style=x.get('styling','')
   if not present(style):issues.append('Supply project-specific styling')
  # The shared still prompt already supplies the neckline for selected writing.
  if haima and b.get('stage')=='selected-writing':
   style=style.replace(' '+rules.VISUAL['neckline']['preference'],'')
  photo=(rules.STILL+' ' if b.get('stage')=='selected-writing' else '')+'Portrait 9:16. '+x['space']+' '+x.get('first_frame',x['first'])+' '+x['cast']+' '+style+' Use natural skin texture and ordinary phone exposure. Keep the mouth free and the gaze directed by the action. No logos, rendered text or face matching.'
  p['casting_prompt']=photo
  if not x['cues']:issues.append('Needs writing');continue
  require(type(x['cues'])==list and all(present(c) and c==c.strip() and '\n' not in c for c in x['cues']),'Bad cue text')
  line=' '.join(x['cues'])
  if b.get('stage')=='regional-rehearsal':
   terms={'ta':('ஹைமா','வீடியோ கால்'),'te':('హైమా','వీడియో కాల్'),'ml':('ഹൈമ','വീഡിയോ കോൾ','വീഡിയോ കോളിൽ'),'kn':('ಹೈಮಾ','ವಿಡಿಯೋ ಕಾಲ್'),'hi':('हायमा','वीडियो कॉल')}[lang]
   if line.count(terms[0])!=1 or terms[0] not in x['cta'] or not any(v in x['cta'] for v in terms[1:]):issues.append('Check Haima and the video call invitation')
   if not present(x.get('first_frame')) or not x.get('beats') or [k for k,_ in x['beats']]!=sorted(set(k for k,_ in x['beats'])) or x['beats'][0][0]<=0 or x['beats'][-1][0]!=len(x['cues']) or not all(present(v) for _,v in x['beats']):issues.append('Check scene and cue alignment')
  if not all(present(x.get(k)) for k in FIELDS):issues.append('Incomplete creative brief')
  if lang=='ta' and not present(x.get('roman')):issues.append('Tamil needs a Roman reading')
  if b.get('stage')=='selected-writing':
   if not (x.get('first_frame') and x.get('beats') and [i for i,t in x['beats'] if present(t)]==[1,2,3] and len(x['beats'])==3):issues.append('Supply the opening frame and one action per spoken cue')
   from writer import valid_selection
   if b.get('style')==brand.STYLE or 'caption_cues' in x:
    require(b.get('style')==brand.STYLE and x.get('app')==b['app'] and x['cta']==x['cues'][-1],'Mismatched campaign or invitation')
   if not valid_selection(x):issues.append('Script selection changed')
   if x['cta'] not in x['cues'] or line.count(x['cta'])!=1:issues.append('Check invitation')
  elif not present(x['cta']) or not line.endswith(x['cta']) or line.count(x['cta'])!=1:issues.append('Check ending')
  if not any(BLOCK[lang]<=ord(c)<BLOCK[lang]+128 for c in line) or any(start<=ord(c)<start+128 for code,start in BLOCK.items() if code!=lang for c in line):issues.append('Script mismatch')
  if any(norm(note['phrase']) in norm(line) for note in p['prior_notes'] if note['source']!=b['id'] and norm(note['phrase'])):issues.append('Recheck earlier language correction')
  for key,value in [('words',line),('story',x['family']),('event',x['event']),('cast',x['cast'])]:seen[key,norm(value)].append(p)
  hits=compare(db,line)
  if any(r['exact'] or r['coverage']>=.65 or r['similarity']>=.55 for r in hits):issues.append('Compare with archive before proceeding')
  if len(norm(line))<6:issues.append('Too short for comparison')
  batchkeys[s]=grams(line)
  context={k:b[k] for k in ('id','app','objective','audience','limit')}
  photo=p['casting_prompt']
  motion=f"Up to {b['limit']} seconds, portrait. One continuous {LANG[lang]} voice. "+x['first']+' '+x['change']+' '+x['voice']+' Keep props and light consistent. No baked text, music, second speaker or ad-lib. Let the last syllable finish. Speak only the following once.\n'+line
  motion='Maintain the exact reviewed adult presenter, fit, neckline, fabric and hair from the approved still throughout. '+motion
  if b.get('stage')=='selected-writing':
   p['craft_observation']=read(DATA/'finished-craft.json')[lang]['camera']
   require(x.get('camera')==rules.CAMERA,'Exactly two camera framings required')
   motion=rules.GUIDE+' '+(brand.voice(rules.VOICE,b['app']) if b.get('style') else rules.VOICE)+' '+motion
   beat_text=' '.join('Cue '+str(i)+'. '+v for i,v in x.get('beats',[]))
   motion=motion.replace(x['first']+' '+x['change']+' ',beat_text+' ',1) if x['first'] and x['change'] else motion
   if not x.get('beats') or x['first']!=x['beats'][0][1] or x['change']!=' '.join(t for _,t in x['beats'][1:]):issues.append('Cue directions changed')
   if b['limit']!=rules.SECONDS or not Path(p['clip']['path']).is_file() or sha(Path(p['clip']['path']))!=p['clip']['checksum']:issues.append('Check source clip or duration')
  lock=fingerprint([context,x,p['study'],p['clip'],garment,photo,motion])
  p.update(words=line,look=garment,overlap=hits,version=lock,still=photo,motion=motion,edit=x['cut']+' '+x['critical'],state='DRAFT')
 for pair in seen.values():
  if len(pair)>1:
   for p in pair:p['issues'].append('Repeated story, words, event or cast')
 for i,p in enumerate(detail):
  if not p.get('version'):continue
  for o in detail[:i]:
   if not o.get('version') or o['lang']!=p['lang']:continue
   a=batchkeys[p['id']];z=batchkeys[o['id']]
   if len(a&z)>.64*max(1,min(len(a),len(z))):
    p['issues'].append('Close wording '+o['id']);o['issues'].append('Close wording '+p['id'])
 for p in detail:
  if p['issues']:p['state']='HOLD' if 'version' in p else 'WRITE';p.pop('motion',None);p.pop('still',None)
  else:p['state']='READ ALOUD'
 return detail
def create(b):
 from music_rotation import batch_music
 path=RUN/safe(b['id']);detail=make(b)
 needs,plan=batch_music(b['items'],b['id'])
 path.mkdir(exist_ok=False)
 emit(path/'brief.json',b);emit(path/'direction.json',detail)
 if plan:emit(path/'music-plan.json',plan)
 emit(path/'music-needs.json',needs)
 emit(path/'reading.json',[{k:p[k] for k in ('id','lang','words','version') if k in p} for p in detail])
 emit(path/'review-form.json',form(b,detail))
 return path
def form(b,detail):
 return dict(run=b['id'],reviews=[dict(id=p['id'],version=p.get('version',''),language_editor='',decision='pending',seconds=None,meaning='',phrase='',replacement='',note='',register=False,claims=False,one_action=False,natural=False,parity=False,source_rights=False) for p in detail])
def latest(path):
 f=path/'decisions.jsonl'
 return {(r['id'],r['version']):r for r in lined(f)} if f.exists() else {}
def active(path):
 if (path/'brief.json').exists():require(read(path/'brief.json').get('stage')!='preview-only','Private previews have no production clearance')
 old=read(HERE/'writing/decisions.json')
 require(path.name not in old['withdrawn']+old['legacy_plans'],'Retired draft or visual plan. Use Writing.html.')
def record(path,form):
 active(path)
 b=read(path/'brief.json');cards={x['id']:x for x in make(b)}
 require(form['run']==b['id'] and path.name==b['id'],'Wrong run')
 lines=[];known=set()
 for r in form['reviews']:
  if r['decision']=='pending':continue
  p=cards[r['id']];require(r['id'] not in known,'Duplicate decision');known.add(r['id'])
  require(p.get('version') and r['version']==p['version'],'Version changed')
  require(present(r['language_editor']) and present(r['note']),'Record actual reviewer and reason')
  require(r['decision'] in ('pass','revise','reject'),'Bad decision')
  if r['decision']=='pass' and b.get('stage')=='selected-writing':
   q=next(x['regional'] for x in b['items'] if x['id']==r['id'])
   require(all(r.get(k)==q[k] for k in ('language_editor','seconds','meaning','timing_source')),'Use the approved read')
  if r['decision']=='pass':
   require(not p['issues'] and present(r['meaning']) and all(r[k] is True for k in ('register','claims','one_action','natural','parity','source_rights')),'Review incomplete')
   require(type(r['seconds']) in (int,float) and 0<r['seconds']<=b['limit'],'Read outside limit')
  if r['decision']=='pass' and b.get('stage') in ('regional-rehearsal','selected-writing'):
   require(r.get('human_read') is True and r.get('brand_heard') is True and r.get('timing_source') in ('stopwatch','manual human read','human audio file'),'Human read and brand check required')
  if present(r.get('phrase')):require(r['phrase'] in p['words'],'Quote the exact problem')
  if present(r.get('replacement')):require(present(r.get('phrase')) and r['decision']!='pass','Correction needs original phrase')
  lines.append(dict(r,at=datetime.datetime.now(datetime.timezone.utc).isoformat(),scope=[b['app'],p['lang'],b['objective']],original=p['words']))
 require(lines,'No submitted decisions')
 with (path/'decisions.jsonl').open('a') as f:
  for r in lines:f.write(json.dumps(r,ensure_ascii=False)+'\n')
def package(path,order):
 active(path)
 b=read(path/'brief.json');d=make(b);decisions=latest(path)
 if (b.get('style') or norm(b['app']) in ('haima','hima')) and b['id'] not in read(HERE/'writing/decisions.json')['withdrawn']:require(b.get('stage')=='selected-writing','Use approved writing and regional QC')
 require(order['run']==path.name==b['id'] and present(order.get('product_evidence')) and present(order.get('owner_receipt')),'Need current facts and exact owner decision')
 if b.get('stage') in ('regional-rehearsal','selected-writing'):
  require(order.get('campaign_spelling')==b['app'] and order.get('store_display')==(b['app'] if b.get('style') else 'Hima') and present(order.get('brand_confirmation')),'Resolve store and campaign naming before handoff')
 selected=order['versions'];require(selected and set(selected)<={p['id'] for p in d},'Check IDs')
 if 'stills' in order:continuity.verify_files(RUN,order)
 result=[]
 for p in d:
  if p['id'] not in selected:continue
  key=(p['id'],selected[p['id']]);r=decisions.get(key,{})
  require(p.get('version')==key[1] and not p['issues'] and r.get('decision')=='pass','No valid clearance')
  item={k:p[k] for k in ('id','version','still','edit','words')}
  if 'stills' in order:
   proof=order['stills'][p['id']]
   if b.get('style') or norm(b['app']) in ('haima','hima'):rules.check_portrait(proof)
   require(proof['version']==p['version'] and present(proof['reviewer']) and present(proof['visible_detail']) and all(proof.get(k) is True for k in ('adult','distinct','fit','light','face_readable','scene','continuity','rights','optical_detail','hands_and_teeth','fabric_edges','light_consistent')),'Incomplete visual check')
   require(sha(Path(proof['file']))==proof['sha256'],'Changed still')
   require(present(proof.get('comparison')) and proof.get('compared_to_roster') is True,'Compare the actual stills and record the differences')
   item.update(motion=p['motion'],still_hash=proof['sha256'])
  result.append(item)
 return dict(scope='Offline handoff only. No spend or release.',authorization=order,items=result)
def main():
 ap=argparse.ArgumentParser();sp=ap.add_subparsers(dest='cmd',required=True)
 a=sp.add_parser('plan');a.add_argument('id');a.add_argument('app');a.add_argument('audience');a.add_argument('objective');a.add_argument('split',nargs='+');a.add_argument('--seconds',type=float,default=rules.SECONDS)
 for key in ['compile','compare','wardrobe']:sp.add_parser(key).add_argument('input')
 for key in ['record','handoff','board']:
  a=sp.add_parser(key);a.add_argument('id');a.add_argument('file')
 args=ap.parse_args()
 if args.cmd=='wardrobe':print(casting.import_feedback(Path(args.input)));return
 if args.cmd=='compare':print(json.dumps(compare(connect(),args.input),indent=2));return
 if args.cmd=='plan':
  pairs=[i.split('=') for i in args.split];split={k:int(v) for k,v in pairs};require(len(split)==len(pairs),'Repeated language')
  if norm(args.app) in ('haima','hima'):
   from writer import seeds
   require(all(present(t) for t in (args.audience,args.objective)) and 0<args.seconds<=120,'Check brief')
   plan=dict(id=safe(args.id),stage='writing',app=args.app,audience=args.audience,objective=args.objective,limit=args.seconds,languages=[seeds(k,n,args.id) for k,n in split.items()])
   target=HERE/'writing'/(args.id+'.json')
   with target.open('x') as f:json.dump(plan,f,ensure_ascii=False,indent=2)
   print(target);return
  print(create(allocate(args.id,args.app,args.audience,args.objective,split,args.seconds)));return
 if args.cmd=='compile':
  b=read(Path(args.input))
  if norm(b['app']) in ('haima','hima') and (b.get('stage')!='selected-writing' or not all('casting' in x for x in b['items'])):
   raise ValueError('Select the writing first. Use writer.py --prepare for selected drafts.')
  print(create(b));return
 path=RUN/safe(args.id);doc=read(Path(args.file))
 if args.cmd=='board':
  require(doc['run']==path.name,'Wrong board')
  print(continuity.board(RUN,doc));return
 if args.cmd=='record':record(path,doc)
 else:
  bundle=package(path,doc);target=path/('handoff-'+fingerprint(bundle)[:16]+'.json')
  with target.open('x') as out:json.dump(bundle,out,ensure_ascii=False,indent=2)
  print(target)
if __name__=='__main__':main()
