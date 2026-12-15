import sys
from finish import *
import continuous
path=Path.cwd()
r=read(path/'video/results.json')[0];req=read(path/'video/reserved.json')['requests'][0]
rules.provider('video',r,True);rules.validate('video',req['params'])
im=read(path/'image/results.json')[0]
rules.provider('image',im,True)
assert req['params']['medias'][0]['value']==im['job_id'] and r['lookup_job_id']==r['job_id']
src=path/'video'/r['file_name']
# Patch only the earring region. Preserve adjacent frames through the first turn.
base=path/'clean.mp4'
if not base.exists():
 run(['-i',src,'-i','clean-patch.mkv','-filter_complex',"[0:v]settb=1/24,setpts=N[main];[1:v]settb=1/24,setpts=N[roi];[main][roi]overlay=128:548:enable='between(t,0.35,0.85)+between(t,3,7.60)'[pic]",'-map','[pic]','-map','0:a:0','-c:a','copy','-c:v','libx264','-crf','12','-preset','veryfast','-threads','4',base])
assert audio_hash(src)==audio_hash(base)
x=read(path/'brief.json')['items'][0]
cues=['தோடா, ஜிமிக்கியா?','ரெண்டும்னு சொன்னா','இப்படியே கிளம்பிடுவேன்!','ஹைமால வீடியோ கால் பண்ணி','நீயே சொல்லேன்.']
assert rules.tokens(' '.join(cues))==rules.tokens(x['words'])
times=[[.39,2.23],[3.05,3.79],[3.79,4.82],[5.37,6.56],[6.56,7.60]]
keep=[[9,21],[34,54],[73,116],[129,182]]
dest=path/sys.argv[1]/'TA01'/'Tamil.mp4'
e=continuous.make(ff(),base,dest,dict(lang='ta',cues=cues),times,3.04,0,10,1080,keep)
e.update(source=sha(src),composite=sha(base),job=r['job_id'],image_job=im['job_id'],version=x['version'],audio=audio_hash(dest),camera=rules.CAMERA,cut=e['cut_seconds'],phrases=cues,output=dest.name,sha256=sha(dest),state='Private Tamil preview',repair='Remove extra pendant with hair from same take, hard cut between earring choices, retain source audio in kept intervals.')
rules.proof(e);emit(dest.parent/'evidence.json',e);print(e['energy'],e['times'])
