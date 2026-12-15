import writer as w,direct as d
from memory import *
from check import fails
from copy import deepcopy
import tempfile,gate
profile,rows=w.build()
assert len(profile['moves'])==79 and len(rows)==15
assert Counter(r['lang'] for r in rows)=={k:3 for k in LANG} and all(not x['flags'] for x in rows)
assert all((x['callpart'] in (0,1,2)) for x in rows)
for run in ['voice-study','first-reads','rehearsal-01','tamil-30','cast-30']:fails(lambda:d.active(d.RUN/run))
with tempfile.TemporaryDirectory() as tmp:
 folder=Path(tmp)
 (folder/'round-01.txt').write_bytes((w.HOME/'round-01.txt').read_bytes())
 x=next(x for x in rows if x['id']=='TE2')
 result=dict(round=w.VERS,reviewer='test',choices=[dict(id=x['id'],version=x['version'],decision='keep',note='')])
 fails(lambda:w.prepare('test',['TE2'],folder))
 bad=deepcopy(result);bad['choices'][0]['version']='wrong';fails(lambda:w.record(bad,rows,folder))
 w.record(result,rows,folder)
 fails(lambda:w.prepare('test',['TE2'],folder))
 doc=gate.form([x]);q=doc['reviews'][0];q.update(dict.fromkeys(gate.FIELDS,'Fixture only'));q.update(dict.fromkeys(gate.FLAGS,True))
 q.update(decision='pass',timing_source='stopwatch',seconds=11)
 fails(lambda:gate.submit(doc,rows,folder))
 q['seconds']=8;gate.submit(doc,rows,folder)
 chosen=read(w.prepare('test',['TE2'],folder))['items'][0]
 assert w.valid_selection(chosen,folder)
 assert chosen['cues'][1]==chosen['cta']
 chosen['cues'][-1]+='?'
 assert not w.valid_selection(chosen,folder)
 fails(lambda:w.prepare('test2',['TA2'],folder))
 card=w.seeds('ta',30,'proof')
 assert len(card['scripts'])==30 and all('cast' not in t and 'outfit' not in t for t in card['scripts'])
 print('PASS · verified source rows, regional coverage, rejection blocks, version lock, feedback round trip, script before casting')
