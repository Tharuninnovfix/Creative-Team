from desk import *
# Each triple is a writing assignment. None is an approved script.
ideas="""ta|102|Good news stuck in a group chat|Ask for the tiny detail everyone missed|A half smile fades while the phone is put down.
te|103|A photo everyone liked|Ask for the story just outside the frame|Move an ordinary print aside and lean in.
kn|66|A packed bus and a quiet evening|Start with the one stop he nearly missed|Put a folded ticket on the table after getting home.
ml|67|Friends dismiss a new hobby|Ask to see the very first attempt|Turn an unfinished sketch toward the camera.
hi|108|A collapsing stack of homemade rotis|A friend admits their first one looked like a map|Look down at the plate and suppress a laugh.
ta|68|Arriving out of breath to say one thing|Confess she forgot it the moment he picked up|Set down the grocery bag and catch a breath.
te|43|Asked what is special about home|Trade the first sounds each hears in the morning|Pause as a milk vendor passes outside.
kn|105|A message typed and erased|Let the face finish the joke that text spoils|Put the phone face down and attempt a serious look.
ml|110|An afternoon suddenly free|Offer a choice between two completely different plans|Hold up the book then glance at the rain.
hi|30|Nervous about the first hello|Admit both people rehearsed the same greeting|Two voices start together, then leave a beat.
ta|101|One person always sends voice notes|Let him guess which part made her laugh|Pull out one earbud mid-laugh.
te|104|A playlist nobody can agree on|Each gets one veto and must defend it|Stop tapping along and raise a finger.
kn|49|No one asks how the first day went|Ask which moment made it feel real|Turn a new work lanyard over so no details show.
ml|44|A compliment he never believes|Give one precise thing she noticed|Catch his reaction and soften the tease.
hi|107|An album full of retakes|Pick the least posed photo and explain why|Drop a rehearsed smile.
ta|34|Everyone says the interview was fine|Ask what he almost said instead|Loosen a watch strap and tilt forward.
te|69|A sudden win at a simple game|Challenge him to guess the score from her face|Hold back a cheer and hide the score.
kn|106|First call feels like an interview|Trade a harmless unpopular opinion first|Slide the list of questions out of sight.
ml|38|Quiet after a very busy day|Ask whether he wants a listener or a distraction|Set the cup down and wait for the answer.
hi|47|A hometown word nobody here gets|Have him teach her how to say it properly|Try it once then smile at the mistake.
ta|40|He is about to spoil the ending|Stop him and make a prediction first|A palm interrupts an imaginary reveal.
te|64|A joke only two friends understand|Repeat a single word in the other person’s tone|Look away briefly to avoid laughing.
kn|26|A friendly dispute about who is late|Let her own the excuse before asking for his|Check the clock then give a sheepish look.
ml|109|Everyone replies with the same emoji|Ask to see the real reaction for once|Try the expression and break into a smile.
hi|108|A new plant keeps drooping|A friend asks to see where the pot sits|Turn the pot toward a brighter window.
ta|102|He got through a day he was dreading|Ask which minute finally felt easy|Sit down after taking the shoes off.
te|103|A small everyday victory|Let him choose the ridiculous celebration|Raise a steel tumbler like a trophy.
kn|66|A power cut quiets the street|Ask which sound they can finally hear|Pause beside a window and listen.
ml|67|A trip cancelled at the last minute|Invite him to take a tour of a favourite corner at home|Pan from the packed bag to a balcony chair.
hi|30|A birthday surprise nearly slips out|He notices her grin and guesses wrong|Hold the grin through a gentle denial."""
if __name__=='__main__':
 b=new('Haima',{x:6 for x in langs},10,'Illustrative concept slate only. No approved claims or production order.')
 queued={l:[s for s in b['slots'] if s['language']==l] for l in langs};ordered=[]
 for i,row in enumerate(ideas.splitlines()):
  lang,key,idea,reply,action=row.split('|');s=queued[lang].pop(0)
  s.update(study=key,premise=idea,reply=reply,action=action,wave=1 if i<5 else 2 if i<15 else 3);ordered.append(s)
 b['slots']=ordered
 if Counter(x['status'] for x in status(b))!={'WRITE':30}:raise ValueError('Example failed')
 with (base/'batches'/'example.json').open('x') as f:json.dump(b,f,indent=2,ensure_ascii=False)
