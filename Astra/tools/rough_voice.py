"""Make private synthetic timing probes with installed system voices only."""
import json,subprocess,sys,pathlib
root=pathlib.Path(__file__).resolve().parent.parent
def run():
 v={'TA01':'Vani','TE01':'Geeta','KN01':'Soumya','HI01':'Lekha'}
 base=pathlib.Path('/private/tmp/astra-voicecheck-20261213')
 base.mkdir(exist_ok=True)
 for k,x in json.loads((root/'source/rehearsal.json').read_text()).items():
  if k not in v:continue
  out=base/(k+'.aiff')
  subprocess.run(['/usr/bin/say','-v',v[k],'-o',str(out),' '.join(x['cues'])],check=True)
  print(k,v[k],out.stat().st_size)
  if out.stat().st_size<20000:raise RuntimeError('Empty output')
if __name__=='__main__':run()
