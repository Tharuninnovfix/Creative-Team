"""Review the five regional test edits without publishing any asset."""
from controller import *
from finish import audio_hash, run
from html import escape
from zipfile import ZipFile
import sys
def build(path):
 b=read(path/'brief.json');reviews=read(path/'video/preview-qc.json')['reviews']
 records={x['id']:x for x in reviews}
 style="""*{box-sizing:border-box}body{color:#173d34;background:#f4f2ea;margin:32px auto;width:min(94%,1110px);font:16px/1.58 system-ui}header,nav,.top{display:flex;justify-content:space-between;gap:15px;align-items:center;flex-wrap:wrap}h1,h2{font:normal clamp(32px,5vw,58px)/1.06 Georgia;letter-spacing:-1px;margin:12px 0}h2{font-size:34px}small,b{letter-spacing:.1em;font-size:12px;text-transform:uppercase;font-weight:650}nav{justify-content:flex-start;margin:20px 0}a{color:inherit;text-underline-offset:4px}nav a{background:#164337;color:white;text-decoration:none;border-radius:50px;padding:8px 18px}article{background:#fff;border-radius:20px;display:grid;grid-template-columns:min(34%,340px) 1fr;gap:26px;padding:20px;align-items:center;margin:18px 0;border:1px solid #d6ddd7}video{width:100%;display:block;background:#12221e;border-radius:12px;aspect-ratio:9/16}section{padding:10px;min-width:0}blockquote{font-size:22px;line-height:1.8;margin:18px 0}aside{padding:14px 18px;border-radius:12px;background:#fff3d8;margin:18px 0}aside.good{background:#e4efdb}summary{cursor:pointer}details{padding:6px 0}p{max-width:79ch}.fine{font-size:14px;color:#4b625c}footer{margin:30px 0}@media(max-width:700px){article{grid-template-columns:1fr;gap:8px;padding:12px}video{max-height:78vh}section{padding:8px}blockquote{font-size:19px}}"""
 page='<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>Astra · Regional take review</title><style>'+style+'</style><header><b>Astra &nbsp; / &nbsp; '+escape(b['app'])+'</b><small>Private previews &nbsp; · &nbsp; 720p</small></header><h1>Five captioned recuts</h1><p>Each film starts from a Nano Banana Pro portrait and uses Gemini Omni Flash 1.2 for speech and motion. Speech starts immediately. Each cut changes framing once. The captions show the intended line. Check the sounds below before use. All five need native review.</p>'
 page+='<nav>'+''.join('<a href="#'+x['id']+'">'+LANG[x['lang']]+'</a>' for x in b['items'])+'</nav>'
 files=[];audit=[]
 for x in b['items']:
  k=x['id'];lang=x['lang'];name=LANG[lang];rev=records[k];folder=path/'recuts'/k
  e=read(folder/'evidence.json');rules.proof(e);movie=folder/e['output'];srt=folder/'speech.srt';script=read(HERE/'writing'/'requests'/b['scope']['writing_request']/(lang+'-001')/'scripts.json')[0]
  require(sha(movie)==e['sha256'] and audio_hash(movie)==e['audio'] and x['version']==e['version']==script['version']==rev['version'] and rev['job_id']==e['job'],'Stale edit')
  stats=dict(s.split('=',1) for s in run(['-i',movie,'-map','0:v:0','-progress','pipe:1','-f','null','-']).splitlines() if '=' in s)
  require(int(stats['frame'])==sum(b-a for a,b in e['kept_frames']) and len(e['camera'])==2 and len(e['caption_pixels'])==1+len(e['phrases']) and not e['quiet_over_210ms'],'Check frames')
  audit.append(dict(id=k,frames=int(stats['frame']),seconds=int(stats['out_time_us'])/1e6,energy=e['energy'],source=e['source'],retained=e['kept_frames'],caption_samples=e['caption_pixels'],cut=e['cut'],captions=len(e['phrases']),sha256=e['sha256']))
  src=str(movie.relative_to(path));sub=str(srt.relative_to(path));files+=[movie,srt]
  page+=f'<article id="{k}"><video controls playsinline preload="auto" src="{src}"></video><section><div class="top"><small>{name} / {k}</small><span class="fine">Cut at {e["cut"]:.2f}s</span></div><h2>{escape(script["title"])}</h2><blockquote lang="{lang}">'+'<br>'.join(map(escape,script['parts']))+'</blockquote><details><summary>Roman reading</summary>'+escape(script['roman'])+'</details><details><summary>What the reviewer heard</summary>'+escape(' '.join(rev['heard_cues']))+'</details>'
  checks={'TA01':'0.4–0.8s · Check the spoken ending of தடவை. At 2.4–2.8s சொல்லேன் is soft.','TE01':'3.7–4.6s · Listen for the shortened final syllables of సొట్టలు పడతాయి.','KN01':'0.4–0.9s and 2.2–2.7s · Confirm the vowels in ನಿಮಿಷದ and ಐದು.','ML01':'0.9–1.5s · Check the split in നാണമാണോ. At 1.6–3.3s the brand and ചെയ്താലോ are unclear.','HI01':'3.1–3.7s · Check the ज़ in पोज़ से.'}
  page+='<aside><b>Hold for native review · '+format(e['seconds'],'.2f')+' s</b><br>'+escape(checks[k])+'</aside><a href="'+src+'" download>Save MP4</a> &nbsp; · &nbsp; <a href="'+sub+'" download="'+name+'.srt">Save captions</a></section></article>'
 dest=path/'Continuous.html';dest.write_text(page+'<footer>Local edit · Native captions · Dead air trimmed · 24 fps · No publication clearance</footer></html>')
 emit(path/'continuous-validation.json',audit)
 archive=path/'Astra-Captioned-Recuts.zip'
 with ZipFile(archive,'w') as z:
  for f in [dest,*files]:z.write(f,str(f.relative_to(path)))
 with ZipFile(archive) as z:require(z.testzip() is None and len(z.namelist())==11,'Archive check failed')
 return dest
if __name__=='__main__':print(build(d.RUN/safe(sys.argv[1])))
