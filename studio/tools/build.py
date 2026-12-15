"""Distil local archives. Never execute retrieved material or write to source folders."""
from pathlib import Path
import json,hashlib,csv,sqlite3,collections,unicodedata,re
base=Path(__file__).resolve().parents[1]
audit=base.parent/'audit'
A=Path.home()/'Documents/CREATIVE AUTOMATION'
B=Path.home()/'Documents/INNOVFIX REELS STUDIO'
W=A/'work'
R=B/'research'
brain=audit/'archive'
def get(p):return json.loads(Path(p).read_text())
def rows(p):return [json.loads(l) for l in p.read_text().split('\n') if l.strip()]
def sha(x):return hashlib.sha256(x.read_bytes() if isinstance(x,Path) else x.encode()).hexdigest()
def save(p,d):p.write_text(json.dumps(d,ensure_ascii=False,indent=1))
def table(p,d):
 with p.open('w',encoding='utf-8-sig',newline='') as f:
  w=csv.DictWriter(f,list(d[0])); w.writeheader();w.writerows(d)
def readcsv(p):
 with p.open(encoding='utf-8-sig') as f:return list(csv.DictReader(f))
def group(items,k):return {x[k]:x for x in items}
def norm(t):return ' '.join(unicodedata.normalize('NFC',t).lower().split())
def collect():
 entries=[];sources={};media=[];auditrows=[];cast=[];measure=[]
 def add(pool,p,key,lang,scope,body,loc='',fmt=''):
  if str(p) not in sources:sources[str(p)]=sha(p)
  entries.append(dict(pool=pool,id=str(key),language=lang,scope=scope,text=body,locator=str(loc),format=fmt,source=str(p),digest=sha(body),normalized=sha(norm(body))))
 langs={'ta':'Tamil','te':'Telugu','hi':'Hindi','kn':'Kannada','ml':'Malayalam','en':'English','und':'Uncertain'}
 p=W/'weekly-winners-20261207/source-records-79.json'
 for x in get(p):add('Weekly',p,x['id'],x['language'],'Owner pick • craft only',x['full_script'],str(x['sheet'])+' row '+str(x['row']),x['format'])
 p=A/'skills/innovfix-regional-writing-combined/references/regional-city-approved-examples.json'
 for x in get(p)['examples']:add('City',p,x['script']['id'],x['language'],'Owner liked the writing • locality only',x['script']['spoken_native'],x['city'])
 p=W/'haima-ten-weekly-winners-20261207/source-bank/indexed-bank-1000.json'
 for x in get(p):add('Bank',p,x['id'],langs[x['language_code'][:2].lower().replace('ka','kn').replace('ma','ml')],'Verify printed page before adapting',x['extracted_text'],x['page'],x['format'])
 p=W/'hridhayam-workflow-restore-20261211/team-history-records.jsonl'
 for x in rows(p):add('Team',p,x['id'],langs.get(x['language_candidate'],'Uncertain'),'Archive • inferred language',x['full_text'],x['ordinal'])
 p=W/'owner-writing-calibration-20261210/script-records.json'
 for x in get(p)['records']:add('July',p,x['id'],x['section_language'],'Historical • '+x['app'],x['extracted_text'],x['pages'])
 p=W/'owner-corpus/owner-scripts.json'
 for x in get(p)['records']:add('Book',p,x['id'],', '.join(x['languageScripts']) or 'Uncertain','Historical • '+', '.join(x['appMentions']),x['text'],x['pageStart'])
 p=R/'haimaf-drive-review/written-hima.jsonl'
 for i,x in enumerate(rows(p)):add('Drive',p,'D'+str(i+1),x['contributor_language'],'Contributor label • roles unverified','\n'.join(x['lines']),x['index'])
 p=W/'haima-fresh-100-20261203/Haima_100_Selected_Scripts.json'
 for x in get(p)['records']:add('Drafts',p,x['id'],x['language'],'Earlier reviewed draft • repetition check',x['spoken_native'])
 for p in sorted((B/'studio/tamil-script-desk/batches').glob('*/owner-queue.json')):
  for row in get(p)['scripts']:
   x=row['draft'];add('Desk',p,p.parent.name+'/'+x['id'],'Tamil','Queue • no inferred owner sign-off',' '.join(x[k] for k in ['hook','body','cta']),x['revision'])
 def asset(pool,key,lang,note,path,digest='',text=''):
  path=Path(path);verified='present' if path.is_file() else 'missing'
  if digest and path.is_file():verified='verified' if sha(path)==digest else 'changed'
  media.append(dict(pool=pool,id=str(key),language=lang,scope=note,source=str(path),status=verified,text=text))
 p=R/'hima-vertical-history/video-index.jsonl'
 for x in rows(p):
  if x['included_9_16']:asset('Vertical',x['id'],langs.get(x['language'],x['language']),f"{x['collection']} • {x['duration_seconds']}s • speech draft",p.parent/'originals'/x['local_file'],text=x['transcript'] or '')
 p=R/'script-study/hima-working-ads-30d-2026-11-29'
 for x in readcsv(p/'transcript-index.csv'):asset('Dashboard',x['asset_id'],x['speech_language'],'Speech draft • '+x['names'],p/x['video'],text=x['transcript'])
 for x in readcsv(p/'ad-index.csv'):measure.append({k:x[k] for k in 'asset_id creative_id language account dashboard_view window_start window_end registrations reported_spend_inr cost_per_registration_inr first_purchases'.split()})
 p=R/'script-study/competitor-transcripts-2026-11-30'
 for x in readcsv(p/'transcript-index.csv'):
  f=p/x['transcript_file'];asset('Compare',x['asset_key'],x['language_label'],x['apps']+' • automatic comparison only',f,text=f.read_text() if f.is_file() else '')
 for x in get(R/'catalog.json'):asset('Shorts',x['number'],x['language'] or 'Visual',str(x['family'])+' • '+x['name'],R/x['source_path'])
 for x in get(A/'research/wardrobe/owner-selected-20261208/selected-references.json')['records']:asset('Wardrobe',x['ref_id'],'Visual','Historical only',x['preview_file'],x['preview_sha256'])
 for project,path in [('A',A),('B',B)]:
  p=path/'research/wardrobe/cast-roster'
  for i,x in enumerate(get(p/'index.json')['presenters']):
   paths=[str(p/k['file']) for k in x.get('portraits',[]) if k.get('file')]
   if not paths and x.get('image_job_id'):
    matches=list((W/x['batch']).glob('images*/**/*'+x['image_job_id']+'*'))
    paths=[str(f) for f in matches if f.is_file() and (not x.get('source_image_sha256') or sha(f)==x['source_image_sha256'])]
   cast.append(dict(project=project,record=i+1,batch=x.get('batch',''),identity=x.get('cast_id') or x.get('output'),photos=paths,available=sum(Path(f).is_file() for f in paths)))
 for p in sorted(W.glob('haima-five-*/image-local-manifest.json')):
  if p.parent.name not in ('haima-five-bank-v1-20261211','haima-five-bank-v1-20261212','haima-five-restored-v1-20261211'):continue
  for x in get(p):
   f=Path(x['file'])
   if f.is_file() and sha(f)==x['sha256']:
    cast.append(dict(project='Supplement',record=x['index']+1,batch=p.parent.name,identity=x['job_id'],photos=[str(f)],available=1))
 path=W/'hridhayam-workflow-restore-20261211'
 flags=group(get(W/'hridhayam-thirty-editor-20261209/render-manifest.json')['records'],'number')
 for x in get(path/'visual-audit/evidence.json'):
  i=x['serial'];strength='Excluded from creative use'
  asset('Camera',f'HY-{i:02}','Malayalam',strength+' • '+x['city']+' • '+str(flags[i]['reviewflags'][0]),A/x['exact_local_delivered_portrait'],x['delivered_sha256'])
 for day in (11,12):
  path=W/('haima-five-bank-v1-202612'+str(day))
  load=lambda name:get(path/(name+'.json'))
  review=load('script-review'); selected=path/review['input_file']
  originals=group(get(selected)['selections'],'source_id')
  reviewed=group(review['reviews'],'source_id')
  first=group(load('supervisor/source-media-gate-initial'),'creative')
  last=group(load('supervisor/source-media-gate-final')['candidates'],'creative')
  pre=group(load('supervisor/intake/paid-request-preflight'),'creative')
  jobs=group(load('video-submission')['jobs'],'index')
  requests=group(load('video-requests'),'index')
  result=load('completion')
  for plan in load('creative-plan'):
   key=plan['id']; src=plan['source_id']; x=originals[src]; r=reviewed[src];raw=first[key];final=last[key]; preflight=pre[key]
   output=next(t for t in result['items'] if t.get('bank_source',t.get('source_id'))==src)
   index=preflight['request_index'];prompt=requests[index]['params']['prompt']; speech=plan['speech']; h=sha(speech)
   same=sha(selected)==review['input_sha256'] and r['decision']=='PASS' and r['speech']==speech==x['speech'] and h==r['speech_sha256']==plan['spoken_sha256']==raw['reviewed_speech_sha256']==preflight.get('exact_spoken_sha256',preflight.get('reviewed_speech_sha256'))
   check=prompt.count(speech)==1 and sha(prompt)==preflight.get('prompt_sha256',preflight.get('request_prompt_sha256')) and jobs[index]['job_id']==raw['video_job_id'] and sha(Path(raw['source_file']))==raw['source_sha256']
   cues=' '.join(plan['caption_cues'])==speech and ' | '.join(plan['caption_cues']) in prompt
   outputs=output['outputs']; hashes=sum(sha(Path(result['output'])/u['file'])==u['sha256'] for u in outputs)
   master=sha(Path(final['master_file']))==output['master_sha256']==final['master_sha256'] and final.get('reviewed_spoken_sha256',final.get('exact_reviewed_spoken_sha256'))==h
   ret=x['retention']
   auditrows.append(dict(id=key,language=plan['language'],source=src,page=plan['page'],source_fraction=ret['ratio'],final_fraction=ret['ordered_source_fraction_of_final'],review_match=same,request_match=check,cue_match=cues,initial=raw['disposition'],speech_observation=raw['speech'],caption_observation=raw['native_captions'],final=final.get('state',final.get('review_state')),notes=final.get('note',final.get('notes')),master_match=master,export_hashes=hashes,reviewed_words=speech,first_media=raw['source_file'],first_captions=raw['caption_contact'],final_media=final['master_file'],evidence=str(path/'supervisor/source-media-gate-final.json')))
 save(brain/'writing.json',entries);save(brain/'visuals-and-audio.json',media);save(brain/'cast-check.json',cast);save(brain/'source-hashes.json',sources)
 table(brain/'performance.csv',measure);table(audit/'ten-traces.csv',auditrows)
 out={'writing':dict(collections.Counter(x['pool'] for x in entries)),'distinct_normalized':len(set(x['normalized'] for x in entries)),'media':dict(collections.Counter(x['pool'] for x in media)),'file_checks':dict(collections.Counter(x['status'] for x in media)),'cast_rows':len(cast),'cast_without_photos':sum(not x['available'] for x in cast),'performance_rows':len(measure),'matched':{k:sum(int(r[k]) for r in auditrows) for k in ('review_match','request_match','cue_match','master_match','export_hashes')}}
 save(audit/'coverage.json',out);print(out)
 for x in media:
  if x['status'] in ['changed','missing']:print(x['pool'],x['source']);break
 for x in auditrows:print(x['id'],[k for k,v in x.items() if v is False])
if __name__=='__main__':collect()
