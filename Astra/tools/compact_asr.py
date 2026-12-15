"""Make a lower-memory local copy of the Whisper weights. No source video is read."""
import json,sys
from pathlib import Path
S=Path(__file__).resolve().parents[1]/'study'
sys.path.insert(0,str(S/'.asr-lib'))
import mlx.core as mx
mx.set_default_device(mx.cpu)
mx.set_cache_limit(32*1024*1024)
source=S/'.asr-model';out=S/'.asr-compact';out.mkdir(exist_ok=True)
conf=json.loads((source/'config.json').read_text())
conf['quantization']={'group_size':64,'bits':4}
w=mx.load(str(source/'weights.safetensors'))
final={}
for key in list(w):
 a=w.pop(key)
 if len(a.shape)==2 and key.endswith('.weight') and a.shape[1]%64==0:
  qw,qs,qb=mx.quantize(a,**conf['quantization']);mx.eval(qw,qs,qb)
  final[key]=qw;final[key[:-6]+'scales']=qs;final[key[:-6]+'biases']=qb
 else:final[key]=a
mx.save_safetensors(str(out/'weights.safetensors'),final)
(out/'config.json').write_text(json.dumps(conf))
print('ready')
