"""Owner controls shared by Master Brain, the editor and both submission routes."""
import re,unicodedata
from memory import DATA,read,fingerprint
SECONDS=10
EDIT_TARGET_SECONDS=8
MODELS={'image':'nano_banana_pro','video':'gemini_omni_flash_1_2'}
CAMERA=['Eye-level vertical phone medium shot with space above the hair and both shoulders visible.',
        'One quick editor punch-in at the conversational turn to a closer eye-level portrait. Hold through the final syllable.']
VISUAL=read(DATA/'owner-visual-direction.json')
CAMERA[0]+=' '+VISUAL['composition']
STILL='Capture an unposed conversational instant, eyes meeting the phone, mouth forming the opening sound. Real phone optics, defined lip edges and fabric weave, ordinary pores and fine flyaways. Cool-neutral light and consistent shadows. No beauty smoothing, plastic highlights or posed catalogue smile. '+VISUAL['background']
GUIDE='Speak directly to the lens from the first syllable. A slight lean or shift of expression is enough. No prop interaction. Preserve cool-neutral white balance and natural skin tones. Keep natural blinks, stable teeth and fingers, hair edges and light direction. Avoid synchronized eyebrow lifts and a frozen smile. Keep realistic skin and record one eye-level medium master for a two-framing edit. No generated cuts, zoom, angle changes or third view. Keep eyes and mouth in frame throughout.'
VOICE='Use the exact native words once. Preserve vowel length, consonants, brand pronunciation and question endings. The very first frame is the first spoken syllable. Speak as one flowing thought, with small natural breaths only. Carry straight through the turn and invitation. No pre-roll, wait for a reply, silent pose, spaced-out phrases, restarts or extra repetitions. Use a ten-second source with a quick, connected conversational read targeting an approximately eight-second edited master. Aim for 7.3 to 7.9 seconds of connected speech. A natural delivery may use all ten seconds without rushing the ending. After the complete final syllable, retain natural continuity without adding speech or a staged pose; trim unused tail in the editor. Leave the final two seconds free for one relaxed invitation. Do not stretch the line to fill time. No paraphrase, translation, added voice, music or on-screen text.'
RULES=dict(duration_seconds=SECONDS,edit_target_seconds=EDIT_TARGET_SECONDS,models=MODELS,camera=CAMERA,opening='Meaningful speech from frame one. Target first sound within 100 ms. Review any pause above 210 ms. Cut unplanned duplicates only with heard timing.',still=STILL,voice=VOICE,spoken_qc='Listen to the whole actual take and compare every cue aloud. Hold pronunciation, brand, added, missing, unclear or clipped words.',captions='Local FFmpeg and libass from verified native words. Verify frame zero, each phrase and every layout in the final encode.')
STILL+=' '+VISUAL['composition']
GUIDE+=' '+VISUAL['composition']+' '+VISUAL['handheld']
VOICE=VISUAL['performance']+' '+VOICE+' '+VISUAL['closing']
STILL+=' '+VISUAL['hair']+' '+VISUAL['casting_feedback']['facial_direction']
RULES['neckline']=VISUAL['neckline']
STILL+=' '+VISUAL['neckline']['preference']
GUIDE+=' '+VISUAL['neckline']['motion']
RULES['reference_review']=VISUAL['casting_feedback']['reference_review']
RULES['facial_review']=VISUAL['casting_feedback']['facial_review']
GUIDE+=' '+VISUAL['casting_feedback']['facial_motion']
RULES['glamour']=VISUAL['glamour']
PLAYBACK_CHECKS=tuple(RULES['glamour']['playback_checks'])
PORTRAIT_CHECKS=tuple(VISUAL['casting_feedback']['portrait_checks'])
RULES.update(portrait_checks=PORTRAIT_CHECKS,casting_style=VISUAL['casting_feedback']['styling'],garment_fit=VISUAL['styling'])
RULES.update(guide=GUIDE,closing=VISUAL["closing"],reference=VISUAL["reference"],music_rotation=VISUAL["music_rotation"],voice=VOICE,pace=VISUAL['pace'],night_share=VISUAL['night_share'],editor=VISUAL['editor'],still=STILL,dialogue=VISUAL['dialogue'],background=VISUAL['background'],lighting=VISUAL['light'],caption_highlight=VISUAL['caption_highlight'])
def check(ok,msg):
 if not ok:raise ValueError(msg)
def check_portrait(proof):
 for field in PORTRAIT_CHECKS:
  check(proof.get(field) is True,'Hold before motion. Verify '+field)
def select(kind,requested=None):
 check(kind in MODELS and (requested is None or requested==MODELS[kind]),'Blocked model or automatic selection. Use Nano Banana Pro and Gemini Omni Flash 1.2 only.')
 return MODELS[kind]
def validate(kind,params):
 check('model' in params and params['model']==select(kind),'Provider model mismatch')
 check(params.get('count')==1 and params.get('aspect_ratio')=='9:16' and params.get('prompt','').strip(),'Invalid generation scope')
 schema=next(m for m in read(DATA/'provider-check.json')['models'] if m['id']==params['model'] and m['output_type']==kind)
 check(params['aspect_ratio'] in schema['aspect_ratios'],'Unsupported frame')
 fields={f['name']:f for f in schema['parameters']}
 check(params.get('resolution') in fields['resolution']['options'],'Unsupported resolution')
 if kind=='video':
  refs=params.get('medias',[])
  check(params.get('mode')=='image-to-video' and params['mode'] in fields['mode']['options'] and len(refs)==1 and refs[0]['role']=='start_image' and refs[0]['value'],'Use one verified Nano Banana Pro start image')
  check(params.get('duration')==SECONDS and fields['duration']['min']<=SECONDS<=fields['duration']['max'],'Check duration')
  check(any('start_image' in m.get('roles',[]) for m in schema['medias']),'Check image-to-video support')
 return params
def request(kind,prompt,start=None,resolution=None):
 p=dict(model=select(kind),count=1,aspect_ratio='9:16',resolution=resolution or ('2k' if kind=='image' else '720p'),prompt=prompt)
 if kind=='video':p.update(mode='image-to-video',duration=SECONDS,medias=[dict(role='start_image',value=start)])
 return validate(kind,p)
def provider(kind,entry,complete=False):
 if complete:check(entry.get('model')==select(kind),'Verify actual completed job model before continuing')
 for field in ('model','model_id','effective_model'):
  if field in entry:check(entry[field]==select(kind),'Unexpected effective model')
 for field,change in (entry.get('adjustments') or entry.get('changes') or {}).items():
  if field.split('.')[-1] in ('model','model_id'):check(change.get('used')==select(kind),'Provider attempted a model switch')
  elif change.get('requested')!=change.get('used'):raise ValueError('Provider changed the approved settings')
def tokens(line):
 return re.findall(r'[^\s]+',''.join(c if unicodedata.category(c)[0] in 'LMN' else ' ' for c in unicodedata.normalize('NFC',line).casefold()))
def speech_form(cues):
 return dict(heard_cues=['' for _ in cues],pronunciation_ok=False,brand_ok=False,clean_ending=False,no_extra_speech=False,pronunciation_note='')
def speech(q,cues):
 check(len(cues)>0 and len(q.get('heard_cues',[]))==len(cues) and all(tokens(actual)==tokens(expected) and tokens(expected) for actual,expected in zip(q['heard_cues'],cues)),'Speech hold. Transcribe and compare every spoken cue in order.')
 check(all(q.get(k) is True for k in ('pronunciation_ok','brand_ok','clean_ending','no_extra_speech')) and q.get('pronunciation_note','').strip(),'Speech hold. Check every vowel, brand, word and ending by ear.')
EDIT_FLAGS='immediate_hook continuous_voice no_accidental_repeats natural_skin_and_motion all_captions_visible unhurried_invitation natural_handheld'.split()
def proof(e):
 edit=e.get('dialogue_edit',{})
 check(edit.get('atempo',1)==1,'Hold altered speech speed. Recut at the recorded speed.')
 if edit.get('audio_frames'):
  frames=sum(b-a for a,b in edit['audio_frames'])
  check(frames==edit.get('target_frames') and abs(frames/edit['source_fps']-e['seconds'])<.015,'Hold stretched or padded dialogue.')
 check(0<e['seconds']<=SECONDS,'Edit exceeds the source duration')
 if e.get('duration_review')=='short':raise ValueError('Return short delivery to writing review. Do not pad the take.')
 a=e.get('energy',{})
 check(a.get('first_ms',999)<=100 and a.get('longest_low_ms',999)<=210 and a.get('tail_ms',999)<=210,'Missing immediate start or continuous audio evidence')
 samples=e.get('caption_pixels',[]);intervals=e.get('times',[])
 check(intervals and len(samples)==len(intervals)+1 and e.get('quiet_over_210ms')==[],'Hold missing caption or pace evidence')
 check(samples[0]['frame']==0 and all(p['bright']+p['dark']>120 for p in samples),'Missing caption pixels')
 check(intervals[0][0]==0 and all(b==c for (_,b),(c,_) in zip(intervals,intervals[1:])) and abs(intervals[-1][1]-e['seconds'])<.015,'Discontinuous native captions')
 check(all(a<=p['frame']/24+.042<b for (a,b),p in zip(intervals,samples[1:])),'Wrong phrase sample')
def final(q,cues):
 speech(q,cues)
 for field in PLAYBACK_CHECKS:
  check(q.get(field) is True,'Playback hold. Verify '+field)
 check(isinstance(q.get('styling_note'),str) and q['styling_note'].strip(),'Describe actual fit and framing at opening, turn and close')
 check(all(q.get(k) is True for k in EDIT_FLAGS),'Hold timing, repetition, natural picture or missing captions')
 check(q.get('two_framings') is True and q.get('caption_match') is True and q.get('lip_sync') is True,'Check both framings, native captions and lip sync.')

