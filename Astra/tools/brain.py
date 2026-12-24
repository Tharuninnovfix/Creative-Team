"""Learn structure frequencies from verified originals and preferences from explicit feedback."""
from memory import *
from standard import RULES
def annotate(rows,model):
 data=manual('structure.tsv')
 if len(data)!=len(rows) or {k for k,*_ in data}!=set(rows):raise ValueError('Missing or duplicate structural annotation')
 for k,hook,need,ending in data:
  rows[k].update(hook=hook,need=need,ending=ending)
 for lang,stats in model.items():
  solo=[r for r in rows.values() if r['lang']==lang and r['format']=='UGC']
  stats.update(hooks=Counter(r['hook'] for r in solo),needs=Counter(r['need'] for r in solo),
    transitions=Counter(r['hook']+' → '+r['family'] for r in solo),source_endings=Counter(r['ending'] for r in solo))
def plan(profile,lang,count,seed,log,corrections):
 if lang not in LANG or type(count)!=int or not 1<=count<=1000:raise ValueError('Use 1–1000 scripts per language')
 rows={k:r for k,r in profile['moves'].items() if r['lang']==lang}
 craft=read(DATA/'finished-craft.json')[lang]
 leads=[k for k,v in rows.items() if v['format']=='UGC']
 prefs=[v for v in log.values() if v['lang']==lang]
 # Smoothed preference for a technique. Never use a rating as evidence of sales.
 pos=Counter();neg=Counter()
 for v in prefs:
  for k in v['source']:
   (pos if v['decision']=='keep' else neg)[k]+=1
 weight={k:(2+pos[k])/(4+pos[k]+neg[k]) for k in rows}
 import itertools,random
 contexts=read(DATA/'moments.json')
 situations=list(itertools.product(contexts['moments'],contexts['responses'],contexts['turns']))
 random.Random(fingerprint([seed,lang])).shuffle(situations)
 used=Counter();pairs=Counter();turns=Counter();cards=[];last={}
 for i in range(count):
  def rank(k):
   r=rows[k]
   return (r['hook']==last.get('hook'),r['need']==last.get('need'),(used[k]+1)/weight[k],fingerprint([seed,i,k]))
  a=min(leads,key=rank);r=rows[a]
  b=min((k for k in rows if k!=a),key=lambda k:(pairs[a,k],rows[k]['family']==r['family'],(turns[k]+1)/weight[k],fingerprint([seed,i,a,k])))
  used[a]+=1;pairs[a,b]+=1;turns[b]+=1;last=r
  situation,reply,change=situations[i]
  cards.append(dict(flow=dict(first='Begin speaking on frame one. Make the first second meaningful.',technique=craft['opening' if i%2==0 else 'turn'],revision=craft['avoid'],source_id=craft['example' if i%2==0 else 'second_example'],rhythm='Plan a ten-second source and target an approximately eight-second edit. Write enough for roughly seven fluent seconds. One thought, no wait for a reply. Give the listener a reason to see the reaction now. Stop at the last clear syllable.'),exercise=dict(moment=situation,imagined_reply=reply,possible_turn=change),id=lang.upper()+str(i+1).zfill(2),batch=1+i//25,source=[a,b],hook=r['hook'],need=r['need'],
   opening_lesson=r['move'],body_lesson=rows[b]['move'],watch=[r['risk'],rows[b]['risk']],
   owner_direction=RULES['dialogue'],closing_task=RULES['closing'],
   structure_only=rows[b]['format']))
 for card in cards:
  card['flow'].update(first='Start on the first frame. Give a complete recognizable reason he would want to talk, even with no previous exchange.',rhythm='Quick opening, natural close. On a ten-second source, target an approximately eight-second edit. Aim for 7.3 to 7.9 seconds, allowing up to ten for natural delivery including one unhurried invitation. If short, develop the initial idea. If rushed, trim the setup. No time stretching or filler.',target_words=RULES['pace'][lang])
 return dict(finished_reference=craft,production_controls=RULES,language=LANG[lang],style=profile['language'][lang],exercise_rule='Explore one fresh situation. Change the exercise when it clashes with the brief. Keep the imagined listener silent.',prior_feedback=[{k:v.get(k) for k in ('id','source','decision','note')} for v in prefs],
  regional_notes=corrections,preference_weights=weight,scripts=cards)
