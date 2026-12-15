from pathlib import Path
import json,os,hashlib
from urllib.parse import quote
rows=json.load(open('wardrobe.json'))
for x in rows:
 x['uri']=quote(os.path.relpath(x.pop('path')))
 assert '<' not in x['label'] and '<' not in x['group']
page=Path('wardrobe-template.html').read_text().replace('__CATALOG__',json.dumps(rows,ensure_ascii=False).replace('<','\\u003c'))
Path('Wardrobe.html').write_text(page)
