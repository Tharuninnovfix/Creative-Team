"""Local cut and caption editor. Explicit source, reviewed timings and package required."""
from direct import *
import subprocess, tempfile, captions, brand
fonts={'ta':'Tamil Sangam MN','te':'Kohinoor Telugu','ml':'Malayalam Sangam MN','kn':'Noto Sans Kannada','hi':'Devanagari Sangam MN'}
def ff():
 exe=os.getenv('ASTRA_FFMPEG') or shutil.which('ffmpeg')
 if not exe:
  local=ROOT/'.astra-local'/('ffmpeg.exe' if os.name=='nt' else 'ffmpeg')
  if local.is_file():exe=str(local)
 if not exe:
  known=Path.home()/'Documents/Codex/2026-11-30/hey/work/video-deps/imageio_ffmpeg/binaries/ffmpeg-macos-aarch64-v9.0'
  if known.is_file():exe=str(known)
 require(exe,'Set ASTRA_FFMPEG to FFmpeg with subtitles support');return exe
def run(args,cwd=None):
 return subprocess.run([ff(),'-nostdin','-v','error','-xerror','-n',*map(str,args)],cwd=cwd,check=True,capture_output=True).stdout.decode()
def audio_hash(f):return run(['-i',f,'-map','0:a:0','-c:a','copy','-f','hash','-hash','sha256','-']).strip()
def clock(t):
 cs=round(t*100);return f'{cs//360000}:{cs//6000%60:02}:{cs//100%60:02}.{cs%100:02}'
def subtitles(x,times,end):
 require(len(times)==len(x['cues']),'One measured interval per complete cue')
 if 'caption_cues' in x or 'app' in x:
  from commercial import subtitles as render
  return render(x,times,end)
 lines=['[Script Info]','ScriptType: v4.00+','PlayResX: 1080','PlayResY: 1920','WrapStyle: 0','[V4+ Styles]',
 'Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding',
 'Style: Spoken,'+fonts[x['lang']]+',69,&H00FFFFFF,&H00FFFFFF,&H00150F0D,&H880A0806,-1,0,0,0,100,100,0,0,1,5,2,2,82,82,405,1',
 '[Events]','Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text']
 last=0
 for (a,b),line in zip(times,x['cues']):
  require(last<=a<b<=end and round(a*100)<round(b*100) and not set(line)&set('{}\\\n\r'),'Bad cue boundaries or markup')
  lines.append(f'Dialogue: 0,{clock(a)},{clock(b)},Spoken,,0,0,0,,{captions.style(line,x["lang"],x.get("emphasis"))}');last=b
 return '\n'.join(lines)+'\n'
def edit(x,spec,output,limit):
 raw=Path(spec['file']).resolve();start=spec['in'];end=spec['out']
 require(0<=start<end and end-start<=limit and raw.is_file() and sha(raw)==spec['sha256'],'Bad time range or source hash')
 require(spec.get('clean_text_free') is True and present(spec.get('job')),'Use a clean picture with traceable source')
 import continuous
 require(spec.get('times'),'Listen and supply measured cue intervals relative to the source in-point')
 drops=continuous.surplus(spec['timed_words'],' '.join(x['cues'])) if spec.get('timed_words') else []
 master=output/'portrait.mp4'
 evidence=continuous.make(ff(),raw,master,x,spec['times'],spec.get('turn',spec['times'][1][0]),start,end,1080,extra=drops)
 from private_mix import apply_planned
 apply_planned(master,output.parent,x,evidence)
 # The dashboard alone exports other sizes after approval of the exact mix.
 evidence.update(audio=audio_hash(master),pictures={},spoken_cues=x['cues'],camera=['medium','close'],captions={f:sha(output/f) for f in ['speech.ass','speech.srt']})
 report=run(['-i',master,'-map','0:v:0','-an','-progress','pipe:1','-f','null','-'])
 progress=dict(line.split('=',1) for line in report.splitlines() if '=' in line)
 seconds=int(progress['out_time_us'])/1e6;frames=int(progress['frame'])
 require(frames>0 and abs(seconds-evidence["seconds"])<=.09,'Cut duration mismatch')
 evidence['pictures']['portrait']=dict(sha256=sha(master),frames=frames,seconds=seconds)
 if 'caption_cues' in x:
  evidence.update(caption_cues=x['caption_cues'],caption_app=brand.caption_name(x['app']))
 evidence.update(input=spec,status='NEEDS PLAYBACK',handoff=fingerprint(spec))
 emit(output/'evidence.json',evidence);return evidence
checks=['unhurried_invitation','natural_handheld','immediate_hook','continuous_voice','no_accidental_repeats','natural_skin_and_motion','all_captions_visible','two_framings','brand_ok','no_extra_speech','native_words','pronunciation','mouth_sync','caption_pixels','cue_timing','realism','clean_ending','usage_rights']
def verify(b,path,p,cut,review):
 receipt=read(cut/'evidence.json');s=receipt['input']
 a=latest(path).get((p['id'],p['version']),{})
 require(s['version']==p['version'] and a.get('decision')=='pass' and review['evidence']==fingerprint(receipt),'Stale source or review')
 require(present(review['editor']) and norm(review['editor'])!=norm(a['language_editor']),'Use another reviewer')
 require(all(review.get(k) is True for k in checks) and present(review.get('playback_notes')),'Playback incomplete')
 rules.proof(receipt)
 require(len(receipt.get('caption_pixels',[]))==1+len(receipt['spoken_cues']) and receipt['quiet_over_210ms']==[],'Check every cue and audio continuity')
 require(receipt['camera']==['medium','close'] and all(sha(cut/f)==h for f,h in receipt['captions'].items()),'Check camera and subtitles')
 require(set(receipt['pictures'])=={'portrait'},'Verify the portrait before dashboard approval')
 for key,row in receipt['pictures'].items():require(sha(cut/(key+'.mp4'))==row['sha256'],'Export changed')
 return 'READY FOR OWNER DECISION'
if __name__=='__main__':
 ap=argparse.ArgumentParser();ap.add_argument('name');ap.add_argument('item');ap.add_argument('handoff');ap.add_argument('spec');ap.add_argument('--verify',action='store_true');args=ap.parse_args()
 path=RUN/safe(args.name);b=read(path/'brief.json');x=next(v for v in b['items'] if v['id']==args.item)
 require(b.get('stage')!='selected-writing','Use delivery.py for approved writing and provider checks')
 h=read(Path(args.handoff));require(package(path,h['authorization'])==h and args.item in h['authorization']['versions'],'Stale handoff')
 require('stills' in h['authorization'],'Reviewed still required before edit')
 version=h['authorization']['versions'][args.item];s=read(Path(args.spec));require(version==s['version'],'Wrong source version')
 dest=path/(safe(args.item)+'-'+safe(s['attempt']))
 if args.verify:
  print(verify(b,path,dict(id=args.item,version=version),dest,read(dest/'playback.json')))
 else:
  e=edit(x,s,dest,b['limit']);emit(dest/'playback.json',dict(evidence=fingerprint(e),editor='',playback_notes='',**dict.fromkeys(checks,False)));print(dest)
