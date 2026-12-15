"""Prepare a new planning example and five casting revisions without changing older runs."""
from direct import *
def build():
 b=read(DATA/'pilot.json');b['id']='first-reads'
 original=[(x['outfit'],x['light'],x['age'],x['shape']) for x in b['items']]
 casting.assign(b['items'],b['id'],root=RUN)
 for x,(garment,light,age,shape) in zip(b['items'],original):
  x.update(outfit=garment,light=light,age=age,shape=shape)
  x['casting']['guide']={'ta':'C0224','te':'C0054','kn':'C0358','ml':'C0001','hi':'C0323'}[x['lang']]
 create(b)
 plan=allocate('cast-30','Haima','Adult Tamil listeners','Small everyday moments to share over a call',{'ta':30})
 for x,(key,guide,space,first) in zip(plan['items'],manual('scene-study.tsv')):
  assert x['id']==key
  x.update(space=space,first=first)
  x['casting']['guide']='C%04d'%int(guide)
 create(plan)
if __name__=='__main__':build()
