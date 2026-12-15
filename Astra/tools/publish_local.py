"""Build a local review file. No web server or remote scripts."""
from direct import *
a=read(DATA/'assets.json')
db=connect()
for x in a['looks']:x['src']='looks/'+Path(x['path']).name
def cards(name):
 path=RUN/name;b=read(path/'brief.json')
 return [dict(x,**p) for x,p in zip(b['items'],make(b))]
info=dict(notes=casting.NOTES,langs=LANG,looks=a['looks'],book=a['book'],pdf=Path(a['source']).as_uri(),body=casting.BASE+' '+casting.FIT,shapes=casting.SHAPES,prefs=casting.preferences(),pilot=read(HERE/'writing/scripts.json'),batch=cards('cast-30'),coverage=read(HERE/'coverage.json'),lessons=[dict(r) for r in db.execute('select * from lesson')],films=[dict(r) for r in db.execute('select * from film')])
html=(HERE/'tools/board.html').read_text().replace('/*DATA*/',json.dumps(info,ensure_ascii=False).replace('<','\\u003c'))
(HERE/'Studio.html').write_text(html)
lib=[]
for row in read(DATA/'casting-library.json'):
 theme,note=casting.GUIDES.get(row['id'],('',''))
 lib.append(dict(id=row['id'],date=row['date'],theme=theme,note=note))
(HERE/'References.html').write_text((HERE/'tools/reference-page.html').read_text().replace('/*ROWS*/',json.dumps(lib,ensure_ascii=False).replace('<','\\u003c')))
