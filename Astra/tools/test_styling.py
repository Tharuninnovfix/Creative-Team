"""Offline checks for the Haima styling policy. No provider or media operations."""
import unittest
from collections import Counter
from pathlib import Path
from tempfile import TemporaryDirectory
import casting, standard as rules, controller

class LookChecks(unittest.TestCase):
 def test_single_orders_and_repair(self):
  with TemporaryDirectory() as root:
   folder=Path(root)
   found=[]
   for i in range(10):
    name='test-'+str(i);rows=[dict(id='TA01',lang='ta')]
    casting.assign(rows,name,root=folder)
    found.append(rows[0]['casting']['profile'])
    for key in ([name,name+'-repair'] if i==0 else [name]):
     (folder/key).mkdir()
     casting.emit(folder/key/'brief.json',dict(id=key,items=rows))
   self.assertEqual(found,casting.STYLE['rotation'])
 def test_fresh_ten_across_languages(self):
  with TemporaryDirectory() as folder:
   root=Path(folder)
   for i in range(3):
    name='fresh-'+str(i)
    items=[dict(id='slot'+str(j),lang=lang) for j,lang in enumerate(['ta','te','ml','kn','hi']*2)]
    casting.assign(items,name,root=root)
    casting.check(dict(id=name,app='Haima',items=items),root)
    self.assertEqual(len({x['outfit'] for x in items}),10)
    if i:self.assertTrue(previous.isdisjoint(x['outfit'] for x in items))
    previous={x['outfit'] for x in items}
    (root/name).mkdir()
    casting.emit(root/name/'brief.json',dict(id=name,items=items))
 def test_cut_family_ignores_colour(self):
  self.assertEqual(casting.garment_family(dict(garment='Blue halter dress',category='Dress')),
                   casting.garment_family(dict(garment='Red halter sundress',category='Dress')))
 def test_scale(self):
  with TemporaryDirectory() as root:
   langs=['ta','te','kn','ml','hi']
   rows=[dict(id='TEST'+str(i),lang=langs[i%5]) for i in range(1000)]
   casting.assign(rows,'test-1000',root=Path(root))
   casting.check(dict(id='test-1000',app='Haima',items=rows),Path(root))
   counts=Counter(x['casting']['profile'] for x in rows)
   self.assertEqual(counts,dict(defined=500,streamlined=300,rounded=200))
   self.assertEqual(sum(x['light']=='night' for x in rows),650)
   for lang in langs:
    self.assertEqual(Counter(x['casting']['profile'] for x in rows if x['lang']==lang),dict(defined=100,streamlined=60,rounded=40))
   catalog=casting.catalog()
   for row in rows:
    garment=catalog[row['outfit']]
    self.assertTrue(casting.eligible(garment,casting.preferences()))
    self.assertIn(casting.profile_direction(row),casting.describe(row,garment))
 def test_still(self):
  sample=dict.fromkeys(rules.PORTRAIT_CHECKS,True)
  controller.preview_portrait(sample,{}, {})
  for key in rules.PORTRAIT_CHECKS:
   record=dict(sample,styling_review={'only_styling_differs':True})
   record[key]=False
   with self.assertRaises(ValueError):controller.preview_portrait(record,{}, {})
   del record[key]
   with self.assertRaises(ValueError):rules.check_portrait(record)
 def test_cut(self):
  cues=['one','two','three']
  record=dict.fromkeys([*rules.PLAYBACK_CHECKS,*rules.EDIT_FLAGS,'two_framings','caption_match','lip_sync','pronunciation_ok','brand_ok','clean_ending','no_extra_speech'],True)
  record.update(heard_cues=cues,pronunciation_note='fixture',styling_note='fixture')
  rules.final(record,cues)
  for field in [*rules.PLAYBACK_CHECKS,'styling_note']:
   with self.assertRaises(ValueError):rules.final({**record,field:False},cues)
  for n in range(3):
   with self.assertRaises(ValueError):rules.final(dict(record,heard_cues=cues[:n]+cues[n+1:]),cues)

if __name__=='__main__':unittest.main()
