"""Fit a local text similarity index. Scripts are never returned to the creative planner."""
import csv, hashlib, json, re, sqlite3, unicodedata, math, os, tempfile
from collections import Counter, defaultdict
from pathlib import Path
HERE=Path(__file__).resolve().parents[1]
ROOT=HERE.parent
DATA=HERE/'source'
DB=HERE/'memory.sqlite'
if DB.stat().st_size < 256 and (ROOT/'.astra-local/memory.sqlite').exists():
 DB=ROOT/'.astra-local/memory.sqlite'
PORTABLE=HERE/'portable'
def asset_path(value):
 # Resolve original manifest paths at use time, keeping the evidence immutable.
 p=Path(value)
 if p.is_relative_to(ROOT):return p
 for prefix,location in ((Path('/Users/apple/Documents/6.3 ASTRA VIDEO GENRATION TESTING'),ROOT),
                         (Path('/Users/apple/Documents'),PORTABLE)):
  try:tail=p.relative_to(prefix)
  except ValueError:continue
  if '..' in tail.parts:raise ValueError('Invalid asset path')
  return location/tail
 return p
LANG={'ta':'Tamil','te':'Telugu','kn':'Kannada','ml':'Malayalam','hi':'Hindi'}
CODES={v:k for k,v in LANG.items()}
def read(p):return json.loads(p.read_text())
def emit(p,x):p.write_text(json.dumps(x,ensure_ascii=False,indent=2)+'\n')
def sha(p):
 h=hashlib.sha256()
 with p.open('rb') as f:
  for block in iter(lambda:f.read(1048576),b''):h.update(block)
 return h.hexdigest()
def fingerprint(x):return hashlib.sha256(json.dumps(x,sort_keys=True,ensure_ascii=False,separators=(',',':')).encode()).hexdigest()
def norm(s):
 return ''.join(c for c in unicodedata.normalize('NFC',s).casefold() if unicodedata.category(c)[0] in 'LMN')
def grams(s):
 t=norm(s)
 return {int.from_bytes(hashlib.blake2b(t[i:i+6].encode(),digest_size=8).digest(),'little',signed=True) for i in range(len(t)-5)}
def csvrows(p):
 with p.open(encoding='utf-8-sig') as f:yield from csv.DictReader(f)
def lined(p):
 with p.open() as f:
  for row in f:
   if row.strip():yield json.loads(row)
def manual(name):return [x.split('|') for x in (DATA/name).read_text().strip().splitlines()]
def build():
 home=PORTABLE
 a=home/'CREATIVE AUTOMATION/work'; b=home/'INNOVFIX REELS STUDIO/research'
 c=home/'Codex/2026-12-03/okay/outputs';d=home/'Codex/2026-12-01/hey-chatgpt/outputs'
 evidence={}
 def src(p):
  evidence[str(p)]=sha(p);return p
 tmp=tempfile.NamedTemporaryFile(dir=HERE,delete=False);tmp.close()
 db=sqlite3.connect(tmp.name)
 db.executescript('''
 CREATE TABLE sample(n INTEGER PRIMARY KEY,pool TEXT,ref TEXT,locale TEXT,signature TEXT,weight REAL);
 CREATE TABLE term(g INTEGER,n INTEGER);
 CREATE TABLE frequency(g INTEGER PRIMARY KEY,w REAL);
 CREATE TABLE lesson(id PRIMARY KEY,locale,family,move,warning,format,rowno);
 CREATE TABLE film(id PRIMARY KEY,locale,family,move,path,checksum,url,seconds);
 CREATE TABLE wardrobe(id PRIMARY KEY,garment,path,source_id,checksum,state);
 ''')
 counts=Counter()
 def ingest(pool,key,lang,line):
  counts[pool]+=1
  n=db.execute('insert into sample(pool,ref,locale,signature) values(?,?,?,?)',(pool,str(key),lang,fingerprint(norm(line)))).lastrowid
  db.executemany('insert into term values(?,?)',((g,n) for g in grams(line)))
 snapshot=read(src(a/'weekly-winners-20261207/source-snapshot.json'))
 notes={k:v for k,*v in manual('lessons.tsv')};used=set()
 for tab in snapshot['tabs'][1:]:
  lang=CODES[tab['name']]
  for idx,row in enumerate(tab['head']['values'][3:]+tab['rest']['values'],4):
   key=row[0]; family,move,warning=notes[key];used.add(key)
   db.execute('insert into lesson values(?,?,?,?,?,?,?)',(key,lang,family,move,warning,row[5],idx))
   ingest('weekly',key,lang,row[2])
 if used!=set(notes) or len(used)!=79:raise ValueError('Source sheet and observation IDs differ')
 for x in lined(src(a/'hridhayam-workflow-restore-20261211/team-history-records.jsonl')):
  ingest('team',x['id'],x['language_candidate'],x['full_text'])
 for x in read(src(a/'haima-ten-weekly-winners-20261207/source-bank/indexed-bank-1000.json')):
  ingest('bank',x['id'],x['language_code'],x['extracted_text'])
 for x in read(src(a/'owner-writing-calibration-20261210/script-records.json'))['records']:
  ingest('july',x['id'],x['section_language'],x['extracted_text'])
 for x in read(src(b/'script-study/index.json')):
  ingest('book',x['number'],','.join(x['regional_blocks']),x['body_extract'])
 for i,x in enumerate(lined(src(b/'haimaf-drive-review/written-hima.jsonl'))):
  ingest('drive-text',i+1,x['contributor_language'],' '.join(x['lines']))
 for x in lined(src(c/'scripts/reviewed-script-bank.jsonl')):
  ingest('prior-draft',x['id'],x['language_code'],x['native_text'])
 comp={x['asset_key'] for x in csvrows(src(d/'ugc-1000-research/video-source-ledger.csv'))}
 for x in lined(src(c/'research/regional-reference-candidates.jsonl')):
  if x['kind']=='competitor_asr' and x['reference_id'][5:] in comp:ingest('external-ASR',x['reference_id'],x['language'],x['text'])
 inventory={x['id']:x for x in csvrows(src(ROOT/'audit/originals.csv'))}
 live={str(x['sample']):x for file in ['drive-check.json','drive-shorts.json'] for x in read(src(ROOT/'audit'/file))}
 for num,family,move in manual('film.tsv'):
  item=live[num]; raw=inventory[item['id']];p=asset_path(raw['file']).resolve()
  if p.parent not in (b/'haimaf-drive-review/originals',b/'hima-vertical-history/originals') or not item['sha']==raw['sha']==sha(p):raise ValueError(num)
  db.execute('insert into film values (?,?,?,?,?,?,?,?)',(num,raw['language'],family,move,str(p),item['sha'],item['url'],float(raw['duration'])))
 wardrobe=b/'wardrobe/hima-video-outfits-review-2026-12-01'
 for row in csvrows(src(wardrobe/'wardrobe-manifest.csv')):
  p=wardrobe/row['asset_file'];orig=inventory.get(row['source_drive_id'])
  if orig and orig['sha']==row['source_video_sha256'] and sha(p)==row['asset_sha256']:
   db.execute('insert into wardrobe values(?,?,?,?,?,?)',(row['outfit_id'],row['outfit_name'],str(p),orig['id'],row['asset_sha256'],row['approval_status']))
 for g in read(src(DATA/'assets.json'))['looks']:
  if sha(asset_path(g['path']))!=g['checksum']:raise ValueError(g['id'])
  db.execute('insert into wardrobe values(?,?,?,?,?,?)',tuple(g[k] for k in ('id','garment','path','source_id','checksum','state')))
 db.executescript('create index freq on term(g,n);create index words on term(n);')
 # A repeated export should not increase the importance of a phrase.
 total=db.execute('select count(distinct signature) from sample').fetchone()[0]
 db.create_function('idf',1,lambda n:math.log((total+1)/(n+1))+1)
 db.execute('insert into frequency select g,idf(count(distinct signature)) from term join sample using(n) group by g')
 db.execute('update sample set weight=(select sum(w) from term join frequency using(g) where term.n=sample.n)')
 info=dict(indexed=dict(counts),distinct_text=total,grams=db.execute('select count(*) from frequency').fetchone()[0],garments=db.execute('select count(*) from wardrobe').fetchone()[0],film=db.execute('select count(*) from film').fetchone()[0],families=db.execute('select count(distinct family) from lesson').fetchone()[0],languages=dict(db.execute('select locale,count(*) from lesson group by locale')),snapshot=snapshot['captured_at'],sheet=snapshot['metadata']['spreadsheetUrl'],hashes=evidence)
 db.commit();db.close();os.replace(tmp.name,DB);emit(HERE/'coverage.json',info)
 print({k:v for k,v in info.items() if k!='hashes'})
def connect():
 db=sqlite3.connect(DB.as_uri()+'?mode=ro',uri=True);db.row_factory=sqlite3.Row;return db
def compare(db,line):
 sig=fingerprint(norm(line));features=grams(line)
 if not features:return []
 db.execute('create temp table if not exists q(g INTEGER PRIMARY KEY)');db.execute('delete from q')
 db.executemany('insert into q values(?)',((g,) for g in features))
 db.execute('create temp table if not exists fallback as select max(w) as w from frequency')
 default=db.execute('select w from fallback').fetchone()[0]
 size=db.execute('select sum(coalesce(w,?)) from q left join frequency using(g)',(default,)).fetchone()[0]
 hits=db.execute('''select n,sum(w) shared from q cross join frequency using(g) cross join term using(g) group by n order by shared desc limit 50''')
 answer=[]
 for n,common in hits.fetchall():
  r=db.execute('select * from sample where n=?',(n,)).fetchone()
  sim=2*common/(size+r['weight'])
  answer.append(dict(pool=r['pool'],id=r['ref'],similarity=round(sim,3),coverage=round(common/size,3),exact=r['signature']==sig))
 return sorted(answer,key=lambda v:(v['exact'],v['similarity'],v['coverage']),reverse=True)[:5]
if __name__=='__main__':build()
