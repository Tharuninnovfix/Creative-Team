"""Local Metal acceleration, no cloud inference. Resume from either Whisper engine."""
import os,time,sys,json,wave,hashlib
from pathlib import Path
S=Path(__file__).resolve().parents[1]/'study';D=S/'week-data'
sys.path.insert(0,str(S/'.asr-lib'))
os.environ['HF_HUB_OFFLINE']='1'
os.environ['NUMBA_CACHE_DIR']=str(S/'.asr-cache')
import numpy as np
import mlx_whisper, mlx.core as mx
mx.set_cache_limit(64*1024*1024)
catalog=list(reversed(list(map(json.loads,(S/'new-weeks.jsonl').read_text().splitlines()))))
def one(r):
 k=r['id'];dest=D/(k+'.asr.json')
 if dest.exists() or not (D/(k+'.json')).exists():return False
 with wave.open(str(D/(k+'.wav'))) as f:x=np.frombuffer(f.readframes(f.getnframes()),dtype=np.int16).astype(np.float32)/32768
 obj=mlx_whisper.transcribe(x,path_or_hf_repo=str(S/'.asr-compact'),language=r['lang'],condition_on_previous_text=False,temperature=0.0,word_timestamps=False,verbose=None)
 segs=[];words=[]
 for s in obj['segments']:
  segs.append(dict(start=s['start'],end=s['end'],text=s['text'].strip(),avglogprob=round(float(s['avg_logprob']),2)))
  words.extend([[w['start'],w['end'],w['word'].strip()] for w in s.get('words',[])])
 rec=dict(id=k,language=r['lang'],duration=round(len(x)/16000,3),segments=segs,word_timing=words,transcript=' '.join(s['text'] for s in segs),engine='Whisper large-v3-turbo, Apple Silicon 4-bit offline')
 if not dest.exists():
  tmp=dest.with_suffix('.tmp');tmp.write_text(json.dumps(rec,ensure_ascii=False,default=float));tmp.replace(dest)
 return True
count=0;start=time.time()
while time.time()-start<2400:
 n=0
 for r in catalog:
  if one(r):
   n+=1;count+=1
   if count<=3 or not count%25:print(count,round(time.time()-start,1),flush=True)
 if not n:
  if (S/'.download.finished').exists() or len(list(D.glob('*.asr.json')))==len(catalog):break
  time.sleep(2)
print('done',count)

