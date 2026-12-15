"""Measure all new representatives. VAD here is kept separate from older operator scans."""
from memory import *
import sys,wave
sys.path.insert(0,str(Path.home()/'Documents/CREATIVE AUTOMATION/work/haima-ten-city-20261208/vendor'))
from faster_whisper.vad import VadOptions,get_speech_timestamps
from PIL import Image
import numpy as np
D=HERE/'study/week-data'
out={}
for f in D.glob('*.wav'):
 with wave.open(str(f)) as w:x=np.frombuffer(w.readframes(w.getnframes()),dtype='<i2').astype('float32')/32768
 opts=VadOptions(threshold=.5,min_speech_duration_ms=100,min_silence_duration_ms=200,speech_pad_ms=30)
 a=[[round(t['start']/16000,3),round(t['end']/16000,3)] for t in get_speech_timestamps(x,opts)]
 dur=len(x)/16000
 pic=np.array(Image.open(f.with_suffix('.jpg')).convert('L')).astype(float)
 frames=pic.reshape(3,222,4,126).transpose(0,2,1,3).reshape(12,222,126)[:max(1,round(dur*.65))]
 out[f.stem]=dict(duration=round(dur,3),vad=a,onset=a[0][0] if a else None,gap=round(max([0]+[t[0]-u[1] for u,t in zip(a,a[1:])]),3) if a else None,coverage=round(sum(e-b for b,e in a)/dur,4) if a else None,
 scan=dict(open_brightness=round(float(frames[0].mean()),2),open_contrast=round(float(frames[0].std()),2),edge_detail=round(float(abs(np.diff(frames[0],axis=1)).mean()),2),sample_change=round(float(abs(np.diff(frames,axis=0)).mean()),2) if len(frames)>1 else None))
emit(D.parent/'new-measures.json',out)
print(len(out),sum(bool(r['vad']) for r in out.values()))

