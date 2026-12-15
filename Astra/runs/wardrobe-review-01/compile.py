from pathlib import Path
from collections import Counter,defaultdict
import json,html,hashlib,csv
read=lambda x:json.loads(Path(x).read_text())
inv=read('inventory.json')
g=read('garments.json')
codes=["PDASSSPDDJSPDDP","JSPPDDDDDDSDDDDDLDPDPDDLLDDDDDPDDPPPPPPPAJPDEPJDPJDPPJJJDDPDDDDDEDDJJJEPDLDPMDDPPDSPJDDDMPDPDPJPPPPJ","PLLSLLPPPSDDDTDSSJLDLJDLLPTTPPJDLPDEESSSSDDLPMDSESSSMPDJPPDJDDPADSDDSSSDDDMMJLMSDDPDDEADMDDDLLPMDDPP","PDMAMDDDDDMDDPDDDDDDDDDDDDDDDDLLLLTLDDDMSTDDDEEPSDLLLDDLLLSDDSJSSDDEDDDLLALLLDDJSSSPLLTLTLAAALEDDDPP","JSJDPPLSDLPJJAJASJLDDLLLLLLLLLSKASSSDJJPJDDDDDLDDDDDDMMLJKDLJLLLLLLDLLLLLLPLLJSD","JPDPPSLDPPJMDJDDEJPD","DSSDDPDDPLDDLJSJPDDDSDJSDJEJSSDJDDJLDJDJASTDSSPMPLJD"]
names=dict(D='Dresses',S='Saris',K='Kurtas & suits',J='Denim',P='Tops & separates',E='Occasion wear',L='Loungewear',M='Matching sets',T='Partial views',A='Active & swim')
mapping={'Sari':'S','Dress':'D','Denim':'J','Separates':'P','Lounge':'L','Active':'A','Occasion':'E','Kurti':'K','sari':'S','kurta':'K','kurta and drape':'K','dress':'D','layered dress':'D','top':'P','casual set':'P','layered top':'P','coordinated set':'M','evening look':'E','activewear':'A','festive set':'E','layered casual set':'P'}
override={'J':'R025 R078 R081 R089 R092 R093 R108 R109 R110 R135 R136 R208 R353 R358 W001 W008 W015 W031 W032 W037 W043 W047 W048 W054 W061 W063 W065 W066 W067 W078 W091 W092 W098 H027 H029 H175','S':'R008 R009 R011 R042 R066 R408 R412 R413 R414 H087 H112 H468','D':'R024 R040 R053 R086 R090 R117 R126 R132 R151 R156 R173 R192 R254 R343 R356 R409 W075 W082 W094 H018 F115','P':'R012 R019 R021 R030 R052 R076 R079 R087 R099 R101 R106 R115 R133 R134 R137 R138 R139 R141 R174 R189 R190 R244 R251 R315 R344 R380 R381 R454 H095 H166 H169 H436 F115 F037','E':'R111 R112 R150 R194 R203 R350 R377 W035 W055 W069 W074 H014 H215 H432','K':'R410 R436 W058','A':'R411 R122 H471','L':'R164 R168 R202 R438 W011 W029 W042 W051 F012','T':'R103 R144 R301 R308 R325 R362 R364 R366 R367 R368 R369 R386 R406 R407 R456 F073'}
for j,letter in enumerate(codes):
 subset=[x for x in g[j*100:j*100+100] if x['kind'] in ('archive','face','look')]
 assert len(letter)==len(subset)
 for x,k in zip(subset,letter):x['group']=k
for r in g:
 if r.get('family'):r['group']=mapping[r['family']]
 for k,s in override.items():
  if r['key'] in s.split():r['group']=k
 r['group']=names[r['group']]
 r['label']=r.get('title') or r['group']
 if r['kind']=='drive':
  assert Path('angles',r['key']+'.jpg').is_file()
 if r['kind']=='wardrobe' and r['status']=='pending':r['kind']='proposal'
assert len(set(x['key'] for x in g))==len(set(x['source'] for x in g))==652
assert len({x['source'] for x in g if x['roles']})==137
assert sum(len(x['roles']) for x in g)==140
p=Path.home()/'Documents/INNOVFIX REELS STUDIO/research/wardrobe'
archive=read(p/'asset-index.json')
jobs={z['job']:y for y in archive for z in y['sources'] if z['type']=='account result' and any((p/q).is_file() and (p/q).stat().st_size>0 for q in y.get('local_files',[]))}
ids={x['source'] for x in inv}
print(len(jobs),len(ids),len(ids & jobs.keys()),len(ids|jobs.keys()))
assert (len(jobs),len(ids),len(ids & jobs.keys()))==(12236,2172,1451)
print(Counter(x['group'] for x in g if x['status']=='pending'))
print(Counter(x['group'] for x in g if x['status']=='selected'))
print(Counter(x['kind'] for x in g))
by=defaultdict(list)
for x in inv:by[x['source']].append(x['kind']+' '+x['code'])
with open('Sources.csv','w',encoding='utf-8-sig') as fp:
 w=csv.writer(fp);w.writerow(['Source ID','In account results','Astra references','Recorded scopes','Wardrobe availability'])
 lookup={x['source']:x for x in g}
 for key in sorted(ids|jobs.keys()):
  x=lookup.get(key,{})
  w.writerow([key,key in jobs,' / '.join(by[key]),' / '.join(x.get('roles',[])),x.get('status','')])
with open('Selections.csv','w',encoding='utf-8-sig') as fp:
 w=csv.writer(fp);w.writerow(['Review ID','Selections','Garment category (visual estimate)','Wardrobe status','Reason','Source ID','SHA256'])
 for r in g:
  if r['roles']:w.writerow([r['key'],' / '.join(r['roles']),r['group'],r['status'],r.get('reason',''),r['source'],r['sha']])
study=list(map(json.loads,open('../../study/transcripts.jsonl')))
assert len(study)==3006 and len({x['sha'] for x in study})==2952
assert len(read('../../study/listening.json'))==104
assert read('../../study/patterns.json')['all']['n']==958
assert sum(len(x) for x in read('../../writing/verified.json')['row_hashes'].values())==79
assert len(Path('../../source/observations.tsv').read_text().splitlines())==90
assert len(Path('../../source/lessons.tsv').read_text().splitlines())==79
assert len(Path('../../source/film.tsv').read_text().splitlines())==26
s=read('../../source/owner-visual-direction.json')['casting_feedback']
assert [len(s[k]['observations']) for k in ['reference_review','facial_review']]==[5,4]
Path('wardrobe.json').write_text(json.dumps(g,ensure_ascii=False,indent=1))
