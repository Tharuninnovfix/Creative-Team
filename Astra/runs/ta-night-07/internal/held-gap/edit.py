from controller import *
from finish import ff,audio_hash
import continuous,subprocess
base=Path(__file__).resolve().parent
# This recipe includes one take-specific A/V alignment and original-speed dialogue edit.
b=read(base/'brief.json'); x=b['items'][0]
img=read(base/'image/results.json')[0]
job=read(base/'video/results.json')[0]
for kind,j in [('video',job),('image',img)]:
 rules.provider(kind,j,True)
 assert j['job_id']==j['lookup_job_id'] and j['status']=='completed'
 req=read(base/kind/'reserved.json')['requests'][0]
 rules.validate(kind,req['params'])
 assert req['version']==x['version'] and req['id']=='TA01' and sha(base/kind/j['file_name'])==j['sha256']
 if kind=='video':assert req['params']['medias'][0]['value']==img['job_id']
src=base/'video'/job['file_name']
phrases=['உனக்கு ஒருத்தரைப்','பிடிச்சா என்ன பண்ணுவ?', 'நான் பேச ஏதாவது','சாக்கு தேடுவேன்.', 'இந்தக் கேள்வியே','ஒரு சாக்குதான்.', 'ஹைமால பேசலாமா?']
assert rules.tokens(' '.join(phrases))==rules.tokens(x['words'])
spans=[[16,54],[65,105],[110,146],[158,188]]
offset=2
n=sum(b-a for a,b in spans)
end=n
ratio=n/end
# The closed lips on ப precede the take's audio. Align picture to speech in each retained range.
segments=[];filters=[]
for i,(a,z) in enumerate(spans):
 filters+=[f'[0:v]trim=start_frame={a-offset}:end_frame={z-offset},setpts=PTS-STARTPTS[v{i}]',f'[0:a]atrim=start_sample={a*2000}:end_sample={z*2000},asetpts=PTS-STARTPTS,afade=in:d=0.003,afade=out:st={(z-a)/24-.004}:d=.004[a{i}]'.replace('d=.004','d=0.004')]
 segments.append(f'[v{i}][a{i}]')
filters+=[''.join(segments)+'concat=n=4:v=1:a=1[v][a]','[v]fps=24[vout]',f'[a]aresample=48000[aout]']
tmp=base/'dialogue-master.mov'
if not tmp.exists():
 subprocess.run([ff(),'-nostdin','-n','-v','error','-i',str(src),'-filter_complex',';'.join(filters),'-map','[vout]','-map','[aout]','-c:v','libx264','-crf','11','-preset','veryfast','-threads','4','-pix_fmt','yuv420p','-c:a','pcm_s16le',str(tmp)],check=True)
print('audio',continuous.continuity(ff(),tmp),continuous.silences(ff(),tmp,0,end/24,.10),flush=True)
edges=[round(continuous.remap(spans,a)/ratio,2) for a in [0,1.21,2.71,3.56,4.58,5.29,6.59,8]]
edges[-1]=end/24
times=[list(pair) for pair in zip(edges,edges[1:])]
picture={'crop':[864,1536,102,384]}
data=dict(phrases=phrases,times=times,turn=edges[4],emphasis=['ஒருத்தரைப்','பிடிச்சா','பேச','சாக்கு','கேள்வியே','சாக்குதான்','ஹைமால'])
print(data,flush=True)
out=base/'preview/TA01/Tamil.mp4'
out.parent.parent.mkdir(exist_ok=True)
ev=continuous.make(ff(),tmp,out,dict(lang='ta',cues=phrases,emphasis=data['emphasis']),times,data['turn'],0,end/24,1080,[[0,end]],picture=picture)
plan=dict(source=sha(src),picture=picture,audio_frames=spans,video_frames=[[a-offset,b-offset] for a,b in spans],source_fps=24,atempo=ratio,intermediate=sha(tmp),target_frames=end)
ev.update(picture=picture,dialogue_edit=plan,source=sha(src),job=job['job_id'],image_job=img['job_id'],version=x['version'],audio=audio_hash(out),camera=rules.CAMERA,cut=ev['cut_seconds'],phrases=phrases,output=out.name,sha256=sha(out),state='Private preview for independent playback review.')
try:rules.proof(ev)
except ValueError as error:
 if ev['duration_review']!='short' or 'short delivery' not in str(error):raise
 ev.update(state='Hold for short duration. Original speech speed, no added material.',hold=str(error))
save(out.parent/'evidence.json',ev)
save(base/'timing.json',{'TA01':data});save(base/'frame-edits.json',{'TA01':plan})
print(ev['energy'],ev['seconds'],flush=True)
