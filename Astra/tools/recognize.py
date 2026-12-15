"""Offline transcription for new original exports only, using a locally cached speech model."""
import sys,json,time,pathlib,os,wave,re
from pathlib import Path
import numpy as np
MODEL=Path.home()/'Documents/CREATIVE AUTOMATION/work/haima-ten-city-20261208'
sys.path.insert(0,str(MODEL/'vendor'))
from faster_whisper import WhisperModel
BASE=Path(__file__).resolve().parents[1]/'study'
DATA=BASE/'week-data'
model=WhisperModel(str(MODEL/'reviewer/model-cache/large-v3-turbo'),device='cpu',cpu_threads=5,compute_type='int8',local_files_only=True)
def transcribe(item):
 key=item['id'];lang=item['lang'];p=DATA/key
 with wave.open(str(p.with_suffix('.wav'))) as f:
  x=np.frombuffer(f.readframes(f.getnframes()),dtype=np.int16).astype('float32')/32768
 start=time.time()
 segs,_=model.transcribe(x,language=lang,beam_size=1,word_timestamps=True,temperature=0,condition_on_previous_text=False,repetition_penalty=1.06,chunk_length=min(30,max(4,int(len(x)/16000)+1)))
 segments=[];words=[]
 for s in segs:
  segments.append(dict(start=s.start,end=s.end,text=s.text.strip(),avglogprob=round(s.avg_logprob,2)))
  words.extend([[round(w.start,2),round(w.end,2),w.word.strip()] for w in s.words])
 res=dict(id=key,language=lang,duration=round(len(x)/16000,3),segments=segments,word_timing=words,transcript=' '.join(s['text'] for s in segments),engine='Whisper large-v3-turbo, offline')
 p.with_suffix('.asr.json').write_text(json.dumps(res,ensure_ascii=False))
 return time.time()-start
catalog=list(map(json.loads,(BASE/'new-weeks.jsonl').read_text().splitlines()))
errors=set()
until=time.time()+2100;count=0
while time.time()<until:
 ready=[r for r in catalog if r['id'] not in errors and (DATA/(r['id']+'.json')).exists() and not (DATA/(r['id']+'.asr.json')).exists()]
 if not ready:
  if (BASE/'.download.finished').exists() or len(list(DATA.glob('*.asr.json')))==len(catalog):break
  time.sleep(2);continue
 for row in ready:
  try:
   t=transcribe(row);count+=1
   if count<4 or count%30==0:print(count,row['id'],round(t,2),flush=True)
  except Exception as e:print(type(e).__name__,str(e)[:150],flush=True);errors.add(row['id'])
print(count,'done',len(errors),'errors')
