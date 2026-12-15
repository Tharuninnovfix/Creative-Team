"""Local read-only source scan. Run with bundled Python and pypdfium2."""
import collections, csv, hashlib, json, os, sqlite3, zipfile
from pathlib import Path
import pypdfium2 as pdf
out=Path(__file__).resolve().parents[2]/'audit'
out.mkdir(exist_ok=True)
db=sqlite3.connect(out/'catalog.sqlite')
db.executescript('''
DROP TABLE IF EXISTS files; DROP TABLE IF EXISTS dirs; DROP TABLE IF EXISTS pages; DROP TABLE IF EXISTS archives;
CREATE TABLE files(project,path,ext,size,modified,kind,primary key(project,path));
CREATE TABLE dirs(project,path,direct,recursive,bytes,types,primary key(project,path));
CREATE TABLE pages(sha,page,text,primary key(sha,page));
CREATE TABLE archives(project,path,members,bytes);
''')
errors=[]; pdfs=[]; folders=[]; groups=collections.defaultdict(collections.Counter)
types={'video':'mp4 mov webm mkv m4v avi','image':'png jpg jpeg webp heic avif gif tiff bmp','audio':'mp3 wav m4a aac flac ogg opus','document':'pdf doc docx txt md rtf pages','data':'csv json jsonl sqlite sqlite3 db tsv xlsx xls parquet ndjson','web':'htm html css tsx jsx php','code':'toml py js ts mjs sh yaml yml swift','archive':'zip tar gz 7z dmg'}
kinds={ext:k for k,v in types.items() for ext in v.split()}
for project,dirname in [('A','CREATIVE AUTOMATION'),('B','INNOVFIX REELS STUDIO')]:
 root=Path.home()/'Documents'/dirname
 tree=collections.defaultdict(collections.Counter)
 for base,ds,fs in os.walk(root,topdown=False,onerror=lambda e:errors.append(str(e))):
  p=Path(base); rel=p.relative_to(root); stats=tree[p]; direct=0
  for name in fs+ds:
   f=p/name; path=str(rel/name)
   try:
    s=f.lstat()
    if f.is_symlink(): k='link'
    elif name in ds: continue
    else: k=kinds.get(f.suffix[1:].lower(),'other')
    ext=f.suffix.lower()
    db.execute('insert into files values (?,?,?,?,?,?)',(project,path,ext,s.st_size,int(s.st_mtime),k))
    direct+=1; stats[k]+=1;stats['bytes']+=s.st_size;stats['files']+=1
    if k=='link':continue
    if ext=='.zip':
     with zipfile.ZipFile(f) as z:
      members=z.infolist();db.execute('insert into archives values(?,?,?,?)',(project,path,len(members),sum(x.file_size for x in members)))
    if ext=='.pdf':
     sha=hashlib.sha256(f.read_bytes()).hexdigest()
     if 'receipt-' in name.lower():
      pdfs.append((project,path,sha,'','', 'unrelated receipt excluded'));continue
     if not db.execute('select 1 from pages where sha=?',(sha,)).fetchone():
      doc=pdf.PdfDocument(f)
      for i in range(len(doc)):
       page=doc[i]; t=page.get_textpage(); txt=t.get_text_bounded()
       db.execute('insert into pages values (?,?,?)',(sha,i+1,txt));t.close();page.close()
      doc.close()
     n,c=db.execute('select count(*),sum(length(text)) from pages where sha=?',(sha,)).fetchone()
     pdfs.append((project,path,sha,n,c,'text layer only'))
   except Exception as e: errors.append([str(f),str(e)])
  tree[p.parent].update(stats)
  row=(project,str(rel),direct,stats['files'],stats['bytes'],json.dumps({k:v for k,v in stats.items() if k not in ['files','bytes']}))
  db.execute('insert into dirs values (?,?,?,?,?,?)',row);folders.append(row)
 db.commit()
db.execute('create index files_ext on files(ext)')
db.commit()
for name,cols,rows in [('folders','project path direct recursive bytes types',sorted(folders)),('pdfs','project path sha256 pages characters scope',sorted(pdfs)),('branches','project path direct recursive bytes types',[r for r in sorted(folders) if r[1].count('/')<2 and 'node_modules' not in r[1]])]:
 with (out/(name+'.csv')).open('w',newline='',encoding='utf-8-sig') as f:
  w=csv.writer(f); w.writerow(cols.split()); w.writerows(rows)
(out/'scan-errors.json').write_text(json.dumps(errors,indent=2))
print('errors',errors[:5],'pdfs',len(pdfs))
print(db.execute("select * from dirs where path='.'").fetchall())
