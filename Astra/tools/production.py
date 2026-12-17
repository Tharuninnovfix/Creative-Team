"""One foreground desk. No workers, provider calls or automatic retries."""
from memory import *
import standard as rules
import brand
import argparse,writer as w,gate,direct as d
from direct import require,safe,present
HOME=w.HOME
REQUESTS=HOME/'requests'
def start(name,audience,objective,split,app=None):
 from lock_policy import check_current
 policy=check_current()
 require(all(present(t) for t in (audience,objective)) and split and name!=w.VERS,'Specify an audience and objective')
 path=REQUESTS/safe(name)
 brief=dict(name=name,app='Haima',audience=audience,objective=objective,limit=rules.SECONDS,split=split)
 plans=[w.seeds(k,n,name) for k,n in split.items()]
 if app is not None:
  app=brand.spoken_name(app)
  brief.update(app=app,style=brand.STYLE)
  plans=[brand.brief_for(plan,app) for plan in plans]
 path.mkdir(parents=True,exist_ok=False);emit(path/'request.json',brief);emit(path/'policy.json',policy)
 if app:
  from controller import handoff
  emit(path/'handoff.json',handoff(app))
 for lang,plan in zip(split,plans):
  cards=plan.pop('scripts');emit(path/(lang+'.json'),plan)
  for i in range(0,len(cards),25):
   group=cards[i:i+25];base=path/(lang+'-'+str(1+i//25).zfill(3))
   base.mkdir();emit(base/'plan.json',dict(request=fingerprint(brief),cards=group))
   reading='<Roman opening>|<Roman turn>|<Roman CTA with [APP]>' if app else '<Roman>'
   (base/'draft.txt').write_text(''.join(x['id']+'|'+' '.join(x['source'])+'|<title>|<opening>|<turn>|<ending>\n'+reading+'\n' for x in group))
 return path
def core(x):return grams(' '.join(q for i,q in enumerate(x['parts']) if i!=x['callpart']))
def compare_batches(rows,others):
 past=[(x['id'],x['lang'],norm(x['title']),core(x),norm(x['parts'][0])) for x in others]
 for x in rows:
  g=core(x)
  for key,lang,title,h,start in past:
   if norm(x['title'])==title or (lang==x['lang'] and (start==norm(x['parts'][0]) or len(g&h)>.45*min(len(h),len(g)))):
    x['flags'].append('Repeated idea or wording from '+key);break
def batch(name,part):
 if name==w.VERS:
  require(part=='all','Use round-01 all')
  return HOME,None,*w.build()
 path=REQUESTS/safe(name);base=path/safe(part)
 brief=read(path/'request.json');plan=read(base/'plan.json')
 require(plan['request']==fingerprint(brief) and brief['name']==name,'Request changed')
 source=base/'draft.txt';require('<' not in source.read_text(),'Complete each assigned script')
 profile,rows=w.build(source,name+'/'+part,fingerprint(brief),app=brief['app'] if brief.get('style')==brand.STYLE else None)
 require([(x['id'],x['source']) for x in rows]==[(x['id'],x['source']) for x in plan['cards']],'IDs or regional sources changed')
 if brief.get('style'):
  if 'drafts' in brief:require(sha(source)==brief['drafts'][part],'Only the CTA name may change in a reused order')
  for x in rows:x['master']=brief.get('master',name)
 others=read(HOME/'scripts.json')
 for f in sorted(REQUESTS.glob('*/*/scripts.json')):
  if f.parent==base:continue
  for prior in read(f):
   # Only allow deliberate reuse of the same master for a different product.
   if (brief.get('style') and prior.get('master')==brief.get('master',name)
       and prior.get('app')!=brief['app'] and prior['round'].split('/')[-1]==part
       and sha(f.parent/'draft.txt')==sha(source)):continue
   others.append(prior)
 compare_batches(rows,others)
 return base,brief,profile,rows
def review(name,part):
 base,brief,profile,rows=batch(name,part)
 if not brief:w.publish();return HERE/'Writing.html'
 emit(base/'scripts.json',rows);emit(base/'regional-form.json',gate.form(rows))
 langs={x['lang']:LANG[x['lang']] for x in rows}
 page=(HERE/'tools/writing.html').read_text().replace('/*DATA*/',json.dumps(dict(round=name+'/'+part,rows=rows,profile=profile,langs=langs),ensure_ascii=False).replace('<','\\u003c'))
 if brief.get('style'):
  from html import escape
  page=page.replace('Haima &nbsp;',escape(brief['app'])+' &nbsp;',1)
 page=page.replace('writing/round-01.txt','draft.txt').replace('All 15 scripts','Batch text').replace('First review',name+' / '+part)
 for ref in ('Studio.html','README.md'):page=page.replace('href="'+ref,'href="../../../../'+ref)
 gate.publish(base,profile,rows,HOME)
 target=base/'Writing.html';target.write_text(page);return target
def status(name):
 path=REQUESTS/safe(name);log=w.feedback();regional=gate.latest(HOME);counts=Counter()
 for f in sorted(path.glob('*/plan.json')):
  done=f.parent/'scripts.json';n=len(read(f)['cards'])
  if not done.exists():counts['unwritten or unchecked']+=n;continue
  if (f.parent/'draft.txt').stat().st_mtime_ns>done.stat().st_mtime_ns:counts['recheck draft']+=n;continue
  for x in read(done):
   k=x['version'];s=log.get(k,{}).get('decision','writing review')
   if x['flags']:s='wording hold'
   if s=='keep':s='regional '+regional.get(k,{}).get('decision','review')
   counts[s]+=1
 require(sum(counts.values())==sum(read(path/'request.json')['split'].values()),'Incomplete request')
 return dict(counts)
def main():
 ap=argparse.ArgumentParser();sp=ap.add_subparsers(dest='op',required=True)
 p=sp.add_parser('start');p.add_argument('name');p.add_argument('--app',required=True);p.add_argument('audience');p.add_argument('objective');p.add_argument('split',nargs='+')
 sp.add_parser('status').add_argument('name')
 sp.add_parser('compile').add_argument('file',type=Path)
 for op in ['review','choices','native','direct']:
  p=sp.add_parser(op);p.add_argument('name');p.add_argument('part')
  if op in ['choices','native']:p.add_argument('file',type=Path)
  if op=='direct':p.add_argument('run');p.add_argument('ids',nargs='+')
 a=ap.parse_args()
 if a.op=='start':
  pairs=[s.split('=') for s in a.split];split={k:int(v) for k,v in pairs};require(len(pairs)==len(split),'Repeated language')
  return start(a.name,a.audience,a.objective,split,a.app)
 if a.op=='status':return status(a.name)
 if a.op=='compile':
  from controller import approve_direction
  b=read(a.file);approve_direction(b)
  return gate.compile_run(b)
 if a.op=='review':return review(a.name,a.part)
 base,brief,profile,rows=batch(a.name,a.part)
 if a.op=='direct':
  from controller import production_clearance,agent,ROLES
  writing=production_clearance(base,rows,a.ids)
  target=w.prepare(a.run,a.ids,HOME,rows,brief)
  b=read(target);b['agents']=dict(writing=writing,direction=agent(ROLES[2]),director_note='')
  emit(target,b);return target
 if a.op=='native':gate.submit(read(a.file),rows,HOME)
 else:w.record(read(a.file),rows,HOME)
 return review(a.name,a.part)
if __name__=='__main__':print(main())
