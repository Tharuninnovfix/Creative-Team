from build import *
d=sqlite3.connect(audit/'catalog.sqlite')
roots={'A':A,'B':B}
counts=collections.Counter()
signs=collections.defaultdict(collections.Counter)
hits=[];docs=[]
for project,path,size,ext in d.execute("select project,path,size,ext from files where kind in ('web','data','document','code') and kind!='link'"):
 if any(t in path for t in ['node_modules/','.pnpm-store/','work/reels-studio-merge-20261201/source/','.next/','.sites-checkout/dist/','private-backup-recovery/','/.git/']):continue
 if size>12000000 or ext in ['.pdf','.sqlite','.sqlite3','.db','.xlsx','.parquet']:continue
 f=roots[project]/path
 if f.is_symlink():continue
 text=f.read_text(errors='replace')
 counts[project]+=1
 parts=path.split('/');section='/'.join(parts[:2]) if len(parts)>2 else parts[0]
 if 'wordpress' in text.lower() or 'wp-content/' in text.lower() or 'wp-config.php' in text.lower() or 'wp:post_id' in text.lower():hits.append((project,path))
 c=signs[project,section];c['searched']+=1
 for word,pattern in [('owner','owner.?feedback|owner.?approved|owner.?liked'),('review','review|verdict|qc'),('speech','speech|dialogue|spoken'),('hold','hold|rejected|blocked|unverified'),('camera','physical edit|angle|parallax'),('captions','caption|subtitle'),('routing','spawn|subagent|delegate|wake-up')]:
  if re.search(pattern,text,re.I):c[word]+=1
 if ext=='.md' and (len(parts)<5 or f.name.lower() in ('skill.md','report.md','qa.md','workflow.md','agents.md')):
  docs.append(dict(project=project,path=path,heading=next((v[:125] for v in text.splitlines() if v.startswith('# ')),'')))
table(audit/'reading-map.csv',docs)
table(audit/'text-survey.csv',[dict(project=k[0],section=k[1],**{w:c[w] for w in ['searched','owner','review','speech','hold','camera','captions','routing']}) for k,c in sorted(signs.items())])
save(audit/'site-check.json',dict(files=dict(counts),mentions=hits))
print(counts,len(hits),hits[:10])
