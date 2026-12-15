import json,hashlib
from pathlib import Path
from uuid import UUID
pr=Path('images')
keep=json.load(open('catalog.json'))
ids={x['id'] for x in keep}
assert len(ids)==500 and Path('Select.html').exists()
for r in keep:
    assert hashlib.sha256((pr/(r['id']+'.webp')).read_bytes()).hexdigest()==r['sha256']
    assert Path('thumb',r['code']+'.jpg').is_file()
temps=[]
for x in map(json.loads,open('index.jsonl')):
    name=str(UUID(x['id']))
    if name not in ids:
        f=pr/(name+'.webp')
        if f.is_file() and hashlib.sha256(f.read_bytes()).hexdigest()==x.get('hash'):temps.append(f)
    temps.append(Path('proof',name+'.jpg'))
temps.extend(Path(f'sheet{i}.jpg') for i in range(7))
temps.extend(map(Path,['test.webp','extra5.jpg','extra6.jpg','check.jpg']))
print('Scratch MB',sum(f.stat().st_size for f in temps if f.is_file())//1048576)
for f in temps:
    if f.is_file() and not f.is_symlink():f.unlink()
print('retained',len(list(pr.glob('*.webp'))))
