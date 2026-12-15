"""Dry-run allocation across 34 isolated batches. No production reservations."""
from direct import *
from itertools import combinations
def stress():
 with tempfile.TemporaryDirectory() as td:
  tmp=Path(td);all_rows=[]
  for i,count in enumerate([30]*33+[10]):
   name='test%02d'%i
   rows=[dict(id='item'+str(j),lang=list(LANG)[(i+j)%5]) for j in range(count)]
   casting.assign(rows,name,root=tmp)
   group=dict(id=name,app='Haima',items=rows);casting.check(group,tmp)
   (tmp/name).mkdir();emit(tmp/name/'brief.json',group)
   all_rows.extend(rows)
  codes=[r['casting']['code'] for r in all_rows]
  patterns=[casting.features(i) for i in codes]
  gap=min(sum(x!=y for x,y in zip(a,b)) for a,b in combinations(patterns,2))
  assert gap>=4
  assert len(set(codes))==len({casting.style_key(x) for x in all_rows})==len(all_rows)
  result=dict(scope='Isolated casting metadata test. No images generated or visually validated.',batches=34,slots=len(codes),languages=Counter(x['lang'] for x in all_rows),face_designs=len(set(codes)),minimum_different_trait_groups=gap,base_garments=len(set(x['outfit'] for x in all_rows)),garment_and_tailoring_pairs=len({casting.style_key(x) for x in all_rows}),distinct_wardrobe_hair_and_makeup=len({(x['outfit'],x['casting']['hair'],x['casting']['finish']) for x in all_rows}))
  print(result);emit(HERE/'scale-test.json',result)
if __name__=='__main__':stress()
