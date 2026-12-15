"""Private, static searchable companion. No external fetches or third-party player."""
from study import *
import html
from html import escape as h
rows=series(S/'transcripts.jsonl');idx={r['id']:r for r in rows}
stats_by=read(S/'patterns.json')
latest=series(S/'new-weeks.jsonl');reps={v['id']:v for v in latest}
links=[dict(r,representative=x['id'],status='individually scanned' if r['id']==x['id'] else 'filename relative only') for x in latest for r in [x,*x['alts']]]
table('live-links.csv',links,'path url id representative status size'.split())
written=series(R/'haimaf-drive-review/written-hima.jsonl')
table('team-writing.csv',[dict(d,script='\n'.join(d['lines']),url='https://docs.google.com/document/d/'+d['document_id']+'/edit?tab='+d['tab_id']) for d in written],'source_number date contributor_language script url index'.split())
fields='week lang group pool path url status transcript duration onset gap coverage method id first_audio_id'.split()
data=[{**{k:r.get(k) for k in fields},'alt':[[v['title'],v['url']] for v in reps.get(r['id'],{}).get('alts',[])]} for r in rows]
def link(id):
 r=idx[id];return f'<a target="_blank" rel="noreferrer" href="{h(r["url"])}">W{r["week"]} · {h(Path(r["path"]).name)}</a>'
cards=[]
for code,q in read(DATA/'finished-craft.json').items():
 cards.append(f"""<article><small>{LANG[code]}</small><h3>{h(q['opening'])}</h3><p>{h(q['camera'])}</p>{link(q['example'])}<p>{h(q['turn'])} {h(q['avoid'])}</p>{link(q['second_example'])}</article>""")
tally=sum(bool(r['transcript']) for r in rows)
counts=Counter(r['status'] for r in rows)
bench=''
for key in ['all',*LANG]:
 r=stats_by[key]
 bench+=f'<tr><td>{LANG.get(key,"All five")}</td><td>{r["n"]}</td><td>{r["duration"]:.2f}s</td><td>{r["onset"]:.3f}s</td><td>{r["by_250ms"]}%</td><td>{r["active"]}%</td><td>{r["no_gap_over_400ms"]}%</td></tr>'
layout=(HERE/'tools/study.html').read_text()
for k,v in dict(CARDS=''.join(cards),ROWS=bench,COUNT=len(rows),TEXT=tally,LOW=counts['Low confidence'],WRITTEN=len(written),NONE=counts['No spoken ad copy'],PENDING=counts['Listen manually'],DATA=json.dumps(data,ensure_ascii=False,separators=(',',':')).replace('<',r'\u003c')).items():layout=layout.replace('%%'+k+'%%',str(v))
(S/'Library.html').write_text(layout)
print(len(rows),tally,counts,len(links),len(written))

