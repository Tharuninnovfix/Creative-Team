"""Offline checks for false starts, stutters, silence and missing subtitle renders."""
from finish import *
import continuous as c
from check import fails
from unittest.mock import patch
from copy import deepcopy
from standard import tokens
import writer
assert c.picture_filters({})==''
assert c.picture_filters(dict(crop=[702,1248,308,108],cool=.8)).startswith('crop=702:1248:308:108,colorbalance=')
fails(lambda:c.picture_filters(dict(crop=[702,1248,500,108])))
fails(lambda:c.picture_filters(dict(cool=1.1)))
assert c.surplus([[0,.5,'धीरे'],[.5,1,'धीरे']],'धीरे धीरे')==[]
assert c.surplus([[0,.5,'கால்'],[.5,1,'கால்',True],[1,2,'பண்ணு']],'கால் பண்ணு')==[(.5,1)]
assert c.surplus([[0,.3,'वीडियो'],[.3,.6,'कॉल'],[.6,.8,'वीडियो',True],[.8,1,'कॉल',True]],'वीडियो कॉल')==[(.6,1)]
fails(lambda:c.surplus([[0,.5,'आज'],[.5,1,'आज']],'आज'))
fails(lambda:c.surplus([[0,.5,'आज'],[.5,1,'कल',True]],'आज'))
fails(lambda:c.surplus([[0,.5,'आज']],'आज ही'))
for lang in LANG:
 assert 'AD66FF' in captions.style('Haima video call',lang)
 plan=writer.seeds(lang,3,'cadence')
 assert all('No food' in r['owner_direction'] for r in plan['scripts'])
 assert all('cool-neutral' in s.lower() for s in plan['production_controls']['lighting'].values())
 assert plan['production_controls']['night_share']==.65
 assert 'center her eyes' in plan['production_controls']['still'] and 'shoulders balanced' in plan['production_controls']['still']
 assert all(r['flow']['source_id'] for r in plan['scripts']) and 'first frame' in plan['production_controls']['voice']
with tempfile.TemporaryDirectory() as td:
 root=Path(td);f=root/'test.mp4'
 run(['-f','lavfi','-i','color=c=navy:s=360x640:r=24:d=4','-f','lavfi','-i','sine=frequency=500:duration=4','-af',"volume=0:enable='lt(t,0.45)+between(t,1.5,2.0)+gt(t,3.6)'",'-c:v','libx264','-pix_fmt','yuv420p','-c:a','aac',f])
 x=dict(lang='hi',cues=['आज ही','वीडियो कॉल','करें?'])
 times=[[.42,1.52],[1.95,3.15],[3.15,3.65]]
 e=c.make(ff(),f,root/'good'/'good.mp4',x,times,2,0,4,360,extra=[(2.4,2.7)])
 fails(lambda:c.standard.proof(e))
 assert e['zoom']['frames']==4 and e['duration_review']=='short'
 assert 2.2<e['seconds']<2.9 and e['times'][0][0]==0 and not e['quiet_over_210ms'] and len(e['caption_pixels'])==4
 with patch.object(captions,'style',lambda *a:''):
  fails(lambda:c.make(ff(),f,root/'bad'/'bad.mp4',x,times,2,0,4,360))
 print('PASS exact repeated phrases, retained intentional words, failed unknown changes, trimmed PCM and video, frame zero and per-phrase caption detection, empty render blocked')

