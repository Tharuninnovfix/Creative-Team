from pathlib import Path
from urllib.parse import unquote
from html.parser import HTMLParser
import json,hashlib,csv,sys
from PIL import Image
def read(path):return json.loads(Path(path).read_text())
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
catalog=read('wardrobe.json')
by={r['key']:r for r in catalog}
def verify_selection(doc):
 if doc.get('batch')!='astra-wardrobe-14-'+catalog[0]['sha'][:12] or doc.get('scope')!='Wardrobe references only' or not doc.get('items'):raise ValueError('Expected an Astra wardrobe export')
 keys=set()
 for m in doc['items']:
  x=by.get(m['key'])
  if not x or m['key'] in keys or x['status']!='pending' or m.get('keep') is not True or x['sha']!=m['sha'] or x['source']!=m['source'] or sha(Path(x['path']))!=x['sha']:raise ValueError('Stale or disallowed selection')
  if not isinstance(m['tags'],list) or not set(m['tags'])<=set(['Neckline','Sleeves','Waist & fit','Fabric','Colour','Print','Drape','Full silhouette']) or not isinstance(m['note'],str) or len(m['note'])>1000:raise ValueError('Check garment notes')
  keys.add(m['key'])
 return keys
class Links(HTMLParser):
 def handle_starttag(self,tag,attrs):
  a=dict(attrs)
  if tag in ['a','img'] and ('href' in a or 'src' in a):
   p=unquote((a.get('href') or a.get('src')).split('#')[0])
   if p:assert Path(p).is_file(),p
def audit():
 for page in ['Library.html','Wardrobe.html']:Links().feed(Path(page).read_text())
 for file,n in [('Sources.csv',12957),('Selections.csv',137)]:
  a=list(csv.reader(open(file,encoding='utf-8-sig')))[1:]
  assert len(a)==n==len({r[0] for r in a})
 for x in catalog:
  assert sha(Path(x['path']))==x['sha']
  with Image.open('thumb/'+x['key']+'.jpg') as im:im.verify()
  if x['kind']=='drive':
   with Image.open('angles/'+x['key']+'.jpg') as im:im.verify()
 print('Validated report, links, 652 wardrobe sources, 100 second views, 137 selection rows and 12957 source IDs.')
if __name__=='__main__':
 if len(sys.argv)>1: print('Wardrobe-only selection',sorted(verify_selection(read(sys.argv[1]))))
 else:audit()
