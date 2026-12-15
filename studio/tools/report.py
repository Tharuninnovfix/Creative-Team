from desk import *
from base64 import b64encode
from html import escape as e
cards=registry()
for x in cards.values():
 x['image']='data:image/jpeg;base64,'+b64encode(Path(x['sheet']).read_bytes()).decode()
 x['local']=Path(x['file']).as_uri()
data=json.dumps(dict(cards=cards,langs=langs,ideas=get(base/'batches/example.json')['slots']),ensure_ascii=False).replace('<','\\u003c')
template=(base/'tools/report-template.html').read_text()
(base.parent/'Studio.html').write_text(template.replace('/*DATA*/',data))
