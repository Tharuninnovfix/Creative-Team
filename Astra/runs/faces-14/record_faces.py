from face_album import *
src=Path.home()/'Downloads/Astra-faces-14.json'
rows=verify(json.loads(src.read_bytes()))
path=here/'choices-b7bdde9eaf40.json'
proof=json.loads(path.read_text())
assert digest(src)==proof['export_sha256'] and rows==proof['approved'] and len(rows)==20
assert not any(r['tags'] or r['note'] for r in rows)
ids=[r['code'] for r in rows]
n=sum(bool(by[k]['videos']) for k in ids)
assert n==11
observations=[
 dict(examples=['F003','F009','F034','F049','F097','F100'],detail='Most of the warmth comes from steady eye contact and a small, relaxed smile. A slight lift on one side makes it feel spontaneous.'),
 dict(examples=['F007','F012','F026','F098','F115'],detail='A calm expression also works. Keep the brow line soft, the lip colour close to natural and the texture of the cheeks visible.'),
 dict(examples=['F023','F073','F091','F092','F126'],detail='A broader smile or an open, mid-speech expression works when the conversation calls for it. Let the cheeks move with the words.'),
 dict(examples=['F037','F048','F104','F123'],detail='A slight turn or tilt adds variety. Keep the gaze connected to the lens and both eyes easy to see.')]
assert sorted(k for x in observations for k in x['examples'])==sorted(ids)
make(path,observations)
root=here.parents[1]
policy=root/'source/owner-visual-direction.json'
d=json.loads(policy.read_text());c=d['casting_feedback']
assert c['latest_feedback']=='higgsfield-select-01'
c['latest_feedback']='faces-14'
c['facial_review']=dict(file=str(path.relative_to(root)),sha256=digest(path),approved=len(rows),unmarked=proof['unmarked'],video_linked=n,other_stills=len(rows)-n,scope='Owner approved facial styling. The untagged selections support editorial inferences only. Do not infer disapproval, reuse a likeness, or change wardrobe, hair length, age mix or release status.',observations=observations)
c['styling']='Cast a fresh fictional adult Indian woman with a naturally fair complexion, expressive eyes and softly defined brows. Use subtle eye definition, a natural lip tint and visible skin texture. Let the eyes carry the warmth. Vary facial proportions and smile shape. No skin whitening, overexposure or smoothing.'
c['facial_direction']='Keep both eyes clear and connected to the lens, brows soft, cheeks textured and jaw relaxed. Favour a calm, attentive gaze or a hint of an uneven smile while the first sound forms. A slight head angle is optional. Keep the mouth free to speak.'
c['facial_motion']='Let warmth show in the eyes as speech begins. Let a small smile grow with the words if the line is playful. A quieter line can stay thoughtful. Never hold a grin or pause to pose.'
c['portrait_checks'].append('expression_fits_opening_words')
policy.write_text(json.dumps(d,ensure_ascii=False,indent=2)+'\n')
p=root/'tools/standard.py'
s=p.read_text()
needle="RULES['reference_review']=VISUAL['casting_feedback']['reference_review']"
assert s.count(needle)==1
p.write_text(s.replace(needle,needle+"\nRULES['facial_review']=VISUAL['casting_feedback']['facial_review']\nGUIDE+=' '+VISUAL['casting_feedback']['facial_motion']"))
with (root/'Corrections.md').open('a') as f:f.write("""
## 14 December 2026 · Facial styling review

The owner marked [20 of 138 facial looks](runs/faces-14/Approved.html). Eleven came from video-linked references and nine from other stills. All 118 unmarked items are neutral. Keep the 55 whole-look selections separate. No feature tags or notes were submitted. The following guidance is inferred from the approved examples.

For new original adult presenters, favour soft eye definition and brows, a natural lip tint and visible skin texture. A direct, attentive gaze and a small, relaxed smile recur across the choices. F009 and F034 show this quieter look. F023 and F092 show room for a livelier smile. Let the opening words determine the expression. Start talking immediately, with no held smile or staged head movement. At still review check that the mouth and expression suit the first words in both crops. At playback check that the cheeks and smile move naturally with the speech. Vary facial proportions across languages. Keep the existing long-hair, clothing, lighting, adult age and identity rules. These choices grant no generation or release permission.
""")
