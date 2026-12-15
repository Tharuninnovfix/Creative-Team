"""Build private per-export evidence and ASR search. Do not feed unverified transcripts into writing."""
from memory import *
import statistics as st
S=HERE/'study';D=S/'week-data'
R=Path.home()/'Documents/INNOVFIX REELS STUDIO/research'
def series(file):return [json.loads(s) for s in file.read_text().splitlines() if s.strip()]
def week(name):
 m=re.search(r'(?i)(?:^|[/ _-])w(?:eek)?[ _-]*(\d{1,2})(?!\d)',name)
 return m[1] if m else 'other'
def build():
 scans={r['id']:r for r in series(S/'decode.jsonl')}
 by={}
 for name,key in [('hima-vertical-history','record_file'),('haimaf-drive-review','full_review_record')]:
  for r in series(R/name/'video-index.jsonl'):
   if r.get(key):by[r['id']]=(r,R/name/r[key])
 docs=[];seen={}
 for item in csvrows(ROOT/'audit/originals.csv'):
  k=item['id'];r,path=by[k];j=read(path);s=j['speech'];v=j['visual'];scan=scans[k]
  assert scan['matched'] and 'error' not in scan
  dur=float(item['duration']);a=s.get('voice_activity_seconds') or []
  text=s.get('transcript') or r.get('speech_text') or r.get('transcript') or ''
  doc=dict(id=k,week=week(item['path']),lang=item['language'],group=item['group'],pool=item['pool'],path=item['path'],url=item['url'],duration=dur,
   onset=a[0][0] if a else None,gap=round(max([0]+[f[0]-e[1] for e,f in zip(a,a[1:])]),3) if a else None,
   coverage=round(min(1,sum(e-b for b,e in a)/dur),4) if a else None,
   face=r.get('median_face_width_share'),cuts=len(r.get('possible_cut_seconds') or []),dimensions=v.get('dimensions'),
   transcript=text,engine=s.get('engine'),segments=s.get('segments'),words=s.get('word_timing'),vad=a,scan=scan,sha=item['sha'],audio=item['audio_hash'])
  docs.append(doc)
 measures=read(S/'new-measures.json')
 for r in series(S/'new-weeks.jsonl'):
  k=r['id'];f=D/(k+'.asr.json');m=D/(k+'.json')
  if not m.exists():continue
  v=read(m);s=read(f) if f.exists() else {}
  docs.append(dict(id=k,week=r['week'],lang=r['lang'],group='Additional originals',pool='Live',path=r['path'],url=r['url'],duration=s.get('duration'),
    dimensions=v['dimensions'],transcript=s.get('transcript') or '',engine=s.get('engine'),segments=s.get('segments'),words=s.get('word_timing'),
    sha=v['sha'],audio=v['audio'],sheet=v['sheet']))
  docs[-1].update(measures[k])
 notes=read(S/'listening.json')
 for r in docs:
  r['first_audio_id']=seen.setdefault(r['audio'],r['id'])
  if r['id'] in notes:
   r['asr_original']=r['transcript'];r['transcript']=notes[r['id']]
  r['opening_fragment']=' '.join(r['transcript'].split()[:5]);r['closing_fragment']=' '.join(r['transcript'].split()[-5:])
  text=r['transcript'];terms=text.split()
  r['status']='ASR draft' if text else 'Listen manually'
  if r['pool']=='Live' and (not r['vad'] or any(s.get('avglogprob',0)<-1 for s in r['segments'] or []) or len(terms)>8 and len(set(terms))/len(terms)<.42):r['status']='Low confidence'
  if r['id'] in notes:r['status']='Listening draft' if text else 'No spoken ad copy'
  if '[' in text and r['id'] in notes:r['status']='Low confidence'
  r['method']='Silero VAD 6, 30 ms pad' if r['pool']=='Live' else 'Archived activity detector'
 return docs
def cohort(rows):
 seen=set()
 for r in rows:
  if r['group']=='UGC' and r['lang'] in LANG and r['onset']!=None and 4<=r["duration"]<=15 and r['audio'] not in seen and r['transcript'] and not re.search(r'(?i)(?:^|/)OC_',r['path']):
   seen.add(r['audio']);yield r
def stats(rows):
 def values(k):return [x[k] for x in rows if x.get(k)!=None]
 def pc(test):return round(sum(test(x) for x in rows)*100/len(rows),1)
 def med(k):return round(st.median(values(k)),3) if values(k) else None
 return dict(n=len(rows),duration=med('duration'),onset=med('onset'),by_250ms=pc(lambda x:x['onset']<=.25),by_500ms=pc(lambda x:x['onset']<=.5),by_1s=pc(lambda x:x['onset']<=1),active=round(med('coverage')*100,1),longest_pause=med('gap'),no_gap_over_400ms=pc(lambda x:x['gap']<=.4),face=med('face'),face_n=len(values('face')),cut_candidates=med('cuts'))
def table(name,rows,fields):
 with (S/name).open('w',encoding='utf-8-sig',newline='') as f:
  w=csv.DictWriter(f,fields,extrasaction='ignore');w.writeheader()
  for r in rows:w.writerow({k:("'"+v if isinstance(v,str) and v.startswith(('=','@','-','+')) else v) for k,v in r.items() if k in fields})
if __name__=='__main__':
 rows=build();a=list(cohort(rows));stats_by={}
 for field,keys in [('lang',['all',*LANG]),('week',sorted(set(r['week'] for r in a)))]:
  for k in keys:
   b=[r for r in a if k=='all' or r[field]==k]
   if b:stats_by[k]=stats(b)
 emit(S/'patterns.json',stats_by)
 table('pace.csv',[dict(segment=k,**v) for k,v in stats_by.items()],['segment',*stats_by['all']])
 with (S/'transcripts.jsonl').open('w') as f:
  for r in rows:f.write(json.dumps(r,ensure_ascii=False)+'\n')
 table('scripts.csv',rows,'week lang group pool path url status transcript opening_fragment closing_fragment duration onset gap coverage method face dimensions cuts engine id first_audio_id'.split())
 print(len(rows),Counter((r['pool'],r['status']) for r in rows));print(stats_by['all'])
 print(Counter(r['dimensions'][0] for r in a));print(Counter(r['week'] for r in a))

