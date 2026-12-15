"""Recheck every local original. Decode audio and keyframes independently of the archived analyses."""
from memory import *
from finish import ff
import subprocess, concurrent.futures, numpy as np
OUT=HERE/'study'
def probe(row):
 file=Path(row['file']); key=row['id']
 result={'id':key}
 try:
  result['matched']=sha(file)==row['sha']
  if not result['matched']:raise ValueError('Local checksum changed')
  with tempfile.TemporaryDirectory() as tmp:
   img=Path(tmp)/'key.raw'
   p=subprocess.run([ff(),'-nostdin','-v','error','-skip_frame','nokey','-threads','1','-i',str(file),'-filter_threads','1','-map','0:v:0','-vf','scale=72:112:flags=area,format=gray','-fps_mode','passthrough','-threads','1','-f','rawvideo',str(img),'-map','0:a:0','-ac','1','-ar','8000','-f','s16le','pipe:1'],capture_output=True,timeout=90)
   if p.returncode:
    cmd=p.args.copy();del cmd[4:6];cmd.insert(1,'-y')
    cmd[cmd.index('-vf')+1]='fps=0.6,scale=72:112:flags=area,format=gray'
    p=subprocess.run(cmd,capture_output=True,timeout=90)
    result['fallback']='full decode'
   if p.returncode:raise ValueError(p.stderr.decode()[:250])
   f=np.fromfile(img,dtype='uint8').reshape(-1,112,72).astype('float32')
   x=np.frombuffer(p.stdout,dtype='<i2').astype('float32')
   energy=np.sqrt(np.mean(x[:len(x)//160*160].reshape(-1,160)**2,axis=1))
   noise=np.percentile(energy,12);top=np.percentile(energy,95);loud=energy>max(42,min(top*.17,max(noise*2.1,.055*top)))
   active=np.flatnonzero(np.convolve(loud.astype('int32'),[1,1,1,1],mode='same')>=3)
   result.update(frames=len(f),open_brightness=round(float(f[0].mean()),2),open_contrast=round(float(f[0].std()),2),edge_detail=round(float(np.mean(abs(np.diff(f[0],axis=1)))),2),channel_peak=round(float(abs(x).max()/32768),3),energy_start=round(active[0]*.02,2) if active.size else None,audio_seconds=round(len(x)/8000,3),keyframe_change=round(float(abs(np.diff(f,axis=0)).mean()),2) if len(f)>1 else None)
 except Exception as exc:result['error']=str(exc)
 return result
if __name__=='__main__':
 log=OUT/'decode.jsonl'
 done={x['id'] for x in lined(log) if 'error' not in x} if log.exists() else set()
 rows=[x for x in csvrows(ROOT/'audit/originals.csv') if x['id'] not in done]
 with concurrent.futures.ThreadPoolExecutor(max_workers=5) as pool,log.open('a') as f:
  for i,v in enumerate(pool.map(probe,rows)):
   f.write(json.dumps(v)+'\n');f.flush()
   if not i%250:print(i,v,flush=True)
