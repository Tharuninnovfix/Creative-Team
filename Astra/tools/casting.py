"""Assign clothing and proportions for fictional Haima presenters. No identity inputs."""
from memory import *
NOTES=read(DATA/'style-notes.json')
SHAPES={
 'Balanced':'Balanced shoulders and hips, naturally defined waist and softly rounded outline.',
 'Petite':'Shorter frame, compact torso and a naturally high waist. Keep the proportions adult.',
 'Long line':'Tall frame with a longer torso and a gentle curve into the hips.',
 'Hip led':'Slightly narrower shoulders, natural waist and a fuller line through the hip.',
 'Soft waist':'Rounded silhouette with a subtle waist transition and relaxed posture.',
 'Strong shoulder':'A little width through the shoulders, with a shaped waist and balanced lower half.'}
VISUAL=read(DATA/'owner-visual-direction.json')
BASE=VISUAL['silhouette']
STYLE=VISUAL['glamour']
def profile_direction(x):
 key=x['casting'].get('profile')
 if key not in STYLE['profiles']:raise ValueError('Assign a current silhouette before direction')
 return STYLE['profiles'][key]['direction']
def rotation_start(past,seed):
 # A retained presenter, repair or export does not consume another slot.
 return len({(c['origin'],x['id']) for _,x in past for c in [x['casting']]
             if c['origin']!=seed and c.get('profile') in STYLE['profiles']})
FIT=VISUAL['styling']+' '+VISUAL['neckline']['preference']
PREFERRED_CUTS=frozenset(VISUAL['neckline']['priority_refs'])
LIGHT=VISUAL['light']
NOTES['owner'].update(silhouette=BASE,styling=FIT,lighting=' '.join(LIGHT.values()),background=VISUAL['background'])
def catalog():
 return {r['id']:dict(r,path=str(asset_path(r['path']))) for r in read(DATA/'assets.json')['looks']}
FACES=read(DATA/'faces.json')
# Append styles so saved styling indices continue to refer to their original entries.
BASE_HAIR_COUNT=len(FACES['hair'])
FACES['hair'].extend(VISUAL['casting_feedback']['reference_review']['added_long_hair'])
LONG_HAIR=(0,4,5,6,9,10,13,16,20,25,28,29)+tuple(range(BASE_HAIR_COUNT,len(FACES['hair'])))
TRAITS=['outline','cheeks','eyes','nose','mouth','chin']
GUIDES={'C%04d'%int(k):(theme,note) for k,theme,note in manual('observations.tsv')}
def features(i):
 # A quadratic over 13 values can coincide with another at most twice.
 # Change the mapping per attribute so the same indices do not travel together.
 if type(i)!=int or not 0<=i<13**3:raise ValueError('Invalid casting code')
 return tuple((i%13+(i//13%13)*t+(i//169)*t*t+3*t+7)%13 for t in range(6))
def face(i):
 return ', '.join(FACES[k][v] for k,v in zip(TRAITS,features(i)))
def retired_look(code):
 # Block the full design and its outline/eye combination across every language.
 traits=features(code)
 return any((traits[0],traits[2])==(features(i)[0],features(i)[2])
            for i in VISUAL.get('casting_feedback',{}).get('excluded_codes',[]))
def history(root):
 rows=[]
 for f in sorted(root.glob('*/brief.json'),key=lambda p:p.stat().st_mtime_ns):
  b=read(f)
  for x in b['items']:
   if 'casting' in x:rows.append((b['id'],x))
 return rows
def style_key(x):
 c=x['casting'];return x['outfit'],c['tailoring']
def check(b,root):
 # A revision may retain the same design solely for its own slot.
 past=history(root);occupied={};looks={};grooming={};words={}
 def register(x):
  c=x['casting'];owner=(c['origin'],x['id'])
  for table,key in [(occupied,c['code']),(looks,style_key(x)),(grooming,(c['hair'],c['finish'],x['outfit'])),(words,norm(x['cast']))]:
   if key in table and table[key]!=owner:raise ValueError('Reused presenter or styling for '+x['id'])
   table[key]=owner
 for _,x in past:register(x)
 seen=set()
 for x in b['items']:
  if 'casting' not in x:
   if b.get('style') or norm(b['app']) in ('haima','hima'):raise ValueError('Assign an original presenter after the regional read')
   continue
  c=x['casting'];o=c['origin']
  if o==b['id'] and not any(n==o and r['id']==x['id'] for n,r in past):
   if retired_look(c['code']) or x['outfit'] in VISUAL.get('casting_feedback',{}).get('excluded_outfits',[]):raise ValueError('Owner excluded this look')
  if o!=b['id'] and (b.get('revision_of')!=o or not any(n==o and r['id']==x['id'] and r['lang']==x['lang'] for n,r in past)):raise ValueError('Supply the original run for a revision')
  if c['code'] in seen or face(c['code']) not in x['cast']:raise ValueError('Repeated or mismatched face design')
  seen.add(c['code']);register(x)
def garment_family(row):
 # Compare visible cuts even when the catalog IDs, colours or finishes differ.
 text=row['garment'].lower()
 for family,terms in (
  ('shorts',('shorts',)),('skirt',('skirt',)),('trousers',('jeans','trousers','pants')),
  ('halter',('halter',)),('wrap',('wrap',)),('strapless',('strapless','off-shoulder','off shoulder')),
  ('slip',('slip dress','satin slip')),('sheath',('sheath','bodycon')),
  ('square',('square neck','square-neck')),('sundress',('sundress',))):
  if any(term in text for term in terms):return family
 return row['category']

def assign(items,seed,night=VISUAL['night_share'],root=None):
 import random
 rng=random.Random(fingerprint(seed))
 prefs=preferences();past=history(root if root is not None else HERE/'runs')
 wardrobe=catalog()
 cuts={k:garment_family(r) for k,r in wardrobe.items()}
 pool=[r for r in wardrobe.values() if eligible(r,prefs) and r['id'] not in NOTES['design_choices']['held_from_automatic_rotation']]
 known={};groom=set();tailored=defaultdict(set);seen=set()
 for _,x in past:
  c=x['casting'];seen.add(c['code']);known[style_key(x)]=x
  tailored[x['outfit']].add(c['tailoring']);groom.add((c['hair'],c['finish'],x['outfit']))
 # Exclude previous plans throughout this workspace, including other languages.
 codes=[i for i in range(13**3) if i not in seen and not retired_look(i)];rng.shuffle(codes)
 if len(items)>len(codes):raise ValueError('No unused face designs. Expand the design set before allocating more.')
 def rank():return rng.sample(range(len(items)),len(items))
 dark=set(rank()[:int(len(items)*night+.5)]);young=set(rank()[:int(len(items)*.6+.5)])
 used=Counter();families=Counter();ages=Counter();recent=[r['outfit'] for r in known.values()][-12:]
 previous_looks=set(recent)
 recent_cuts=[cuts[k] for k in recent if k in cuts][-3:]
 start=rotation_start(past,seed)
 fit_shapes={'defined':('Balanced','Hip led','Strong shoulder'),'streamlined':('Long line','Petite','Balanced'),'rounded':('Hip led','Soft waist','Balanced')}
 hairs=list(LONG_HAIR);finishes=list(range(len(FACES['finish'])))
 guides=list(GUIDES);combos=set();last=[];tail=list(range(20))
 for i,x in enumerate(items):
  when='night' if i in dark else 'day'
  # Offset each block so repeated language order does not bind a language to a build.
  cycle=STYLE['rotation']
  block,index=divmod(start+i,len(cycle))
  profile=cycle[(index+2*block)%len(cycle)]
  priority=STYLE['first_choices'][profile]
  if i%len(hairs)==0:rng.shuffle(hairs)
  if i%len(finishes)==0:rng.shuffle(finishes)
  if i%len(guides)==0:rng.shuffle(guides)
  def score(r):
   c=r['category'];k=r['id']
   return (used[k]>0,k in previous_looks if not used[k] else k in recent,k in STYLE['drape_risk'],used[k],
           cuts[k] in recent_cuts[-1:],cuts[k] in recent_cuts,k not in priority,k not in PREFERRED_CUTS,len(tailored[k]),int(c=='Sari' and families[c]>=len(items)//20),families[c]/dict(Dress=5,Lounge=2,Separates=2).get(c,1),rng.random())
  valid=[r for r in pool if r['when'] in (when,'any') and len(tailored[r['id']])<len(tail) and (r['category']!='Sari' or families['Sari']<max(1,len(items)//15))]
  if not valid:raise ValueError('No unused compatible styling remains. Expand eligible designs or revise the scene mix.')
  # Rotate within eligible garments only. Keep hard exclusions and existing
  # day/night, fit, feedback and tailoring limits even in a small wardrobe.
  pick=min(valid,key=score);k=pick['id'];recent=(recent+[k])[-12:]
  recent_cuts=(recent_cuts+[cuts[k]])[-3:]
  used[k]+=1;families[pick['category']]+=1
  construction=rng.choice([a for a in tail if a not in tailored[k]]);tailored[k].add(construction)
  cohort=20 if i in young else 30
  age=cohort+(ages[cohort]+len(seen))%6;ages[cohort]+=1
  # Avoid adjacent similar outlines, gaze and profile even among distinct designs.
  ix=max(range(min(32,len(codes))),key=lambda j:sum(sum(a!=b for a,b in zip(features(codes[j]),f)) for f in last))
  code=codes.pop(ix);last=(last+[features(code)])[-4:]
  h=hairs[i%len(hairs)];f=finishes[i%len(finishes)]
  if (h,f,k) in groom or (h,f) in combos:
   options=[(a,b) for a in hairs for b in finishes if (a,b,k) not in groom and (a,b) not in combos]
   if options:h,f=rng.choice(options)
   else:h,f=rng.choice([(a,b) for a in hairs for b in finishes if (a,b,k) not in groom])
  groom.add((h,f,k));combos.add((h,f))
  x['casting']=dict(origin=seed,code=code,hair=h,finish=f,tailoring=construction,guide=guides[i%len(guides)],profile=profile)
  x['cast']='Fictional adult '+LANG[x['lang']]+' speaker. Face: '+face(code)+'. Hair and styling: '+FACES['hair'][h]+', '+FACES['finish'][f]+'.'
  x['cast']+=' '+VISUAL['hair']
  x['cast']+=' '+VISUAL.get('casting_feedback',{}).get('styling','')
  x.update(outfit=k,age=age,shape=rng.choice(fit_shapes[profile]),light=when)
def treatment(x,g):
 c=x['casting'];method='fabric' if g['category'] in ('Occasion','Sari') else 'drape'
 return 'Adapt the garment with '+FACES[method][c['tailoring']]+'.'
def guidance(x):
 c=x['casting'];theme,note=GUIDES[c['guide']]
 return dict(id=c['guide'],study=theme,note=note,design='P%04d'%(c['code']+1))
def describe(x,g):
 if not (type(x.get('age')) is int and 20<=x['age']<=35 and x.get('shape') in SHAPES and x.get('light') in LIGHT):raise ValueError('Supply adult age, shape and light')
 return f"{BASE} {profile_direction(x)} Design age {x['age']}. {SHAPES[x['shape']]} {g['garment']}. {treatment(x,g)} {FIT} {LIGHT[x['light']]}"
def preferences():
 prefs={}
 for f in sorted((HERE/'feedback').glob('*.json')):
  for v in read(f)['choices']:prefs[v['id']]=v['decision']
 return prefs
def import_feedback(path):
 doc=read(path);refs=catalog()
 if doc['scope']!='Haima wardrobe only' or not doc['reviewer'].strip() or not doc['choices']:raise ValueError('Check reviewer and scope')
 for v in doc['choices']:
  if v['decision'] not in ('include','avoid','reset') or refs[v['id']]['checksum']!=v['checksum']:raise ValueError('Unknown decision or stale reference')
 import datetime
 folder=HERE/'feedback';folder.mkdir(exist_ok=True)
 dest=folder/(datetime.datetime.utcnow().strftime('%Y%m%dT%H%M%S%f')+'.json')
 with dest.open('x') as out:json.dump(doc,out,indent=2,ensure_ascii=False)
 return dest
def eligible(g,prefs):
 if g['id'] in VISUAL.get('casting_feedback',{}).get('excluded_outfits',[]):return False
 d=prefs.get(g['id'])
 return (d=='include' or (d!='avoid' and g['state']=='selected'))
