"""Build the five-language rehearsal with provisional local speech duration checks."""
from direct import *
from finish import ff
import subprocess,wave
def revise():
 b=read(RUN/'first-reads'/'brief.json')
 b.update(id='rehearsal-01',revision_of='first-reads',stage='regional-rehearsal')
 changes=read(DATA/'rehearsal.json')
 for x in b['items']:
  v=changes[x['id']]
  x['previous']=' '.join(x['cues'])
  x.update(v,cta=' '.join(v['cues'][v['cta_start']:]))
 return b
def build():
 active(RUN/'rehearsal-01')
 b=revise();d=make(b)
 for p in d: print(p['id'],p['state'],p['issues'],max(r['similarity'] for r in p['overlap']) if p['overlap'] else 0)
 if any(p['issues'] for p in d):raise ValueError('Resolve draft flags before the pilot')
 path=RUN/b['id']
 if not path.exists():create(b)
 require(read(path/'brief.json')==b and read(path/'direction.json')==d,'A saved draft has changed. Give the revision a new ID.')
 voices={'ta':'Vani','te':'Geeta','kn':'Soumya','hi':'Lekha'}
 old={x['id']:x for x in read(path/'timing.json')} if (path/'timing.json').exists() else {}
 check=[]
 for x,p in zip(b['items'],d):
  key=x['id'];probe=Path('/private/tmp/astra-voicecheck-20261213')/(key+'.aiff')
  row=dict(id=key,version=p['version'],source='unmeasured',duration=None,review='pending',text_sha=fingerprint(p['words']),issues=p['issues'],closest=max((z['similarity'] for z in p['overlap']),default=0))
  if x['lang'] in voices:
   out=path/(key+'.wav')
   if not out.exists():
    require(probe.is_file(),'Missing local timing probe')
    subprocess.run([ff(),'-nostdin','-v','error','-n','-i',str(probe),'-ar','22050','-ac','1','-c:a','pcm_s16le',str(out)],check=True)
   with wave.open(str(out)) as w:
    seconds=w.getnframes()/w.getframerate()
    require(seconds>1 and any(w.readframes(w.getnframes())),'Silent or empty audio')
   row.update(source='Mac '+voices[x['lang']],duration=round(seconds,3),file=out.name,sha256=sha(out))
  if key in old:require(old[key].get('sha256')==row.get('sha256') and old[key]['text_sha']==row['text_sha'],'Timing evidence changed')
  check.append(row)
 emit(path/'timing.json',check)
 print([(r['id'],r['duration']) for r in check])
 html=HERE/'tools/rehearsal.html'
 if html.exists():
  info=dict(langs=LANG,states=latest_for_page(path,d),b=b,d=d,form=read(path/'review-form.json'),timing=check)
  (HERE/'Rehearsal.html').write_text(html.read_text().replace('/*DATA*/',json.dumps(info,ensure_ascii=False).replace('<','\\u003c')))
def latest_for_page(path,d):
 log=latest(path)
 return [log.get((x['id'],x['version']),{}).get('decision','pending') for x in d]
if __name__=='__main__':build()
