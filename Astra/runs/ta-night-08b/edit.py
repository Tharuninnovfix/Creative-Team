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
phrases=['என்னைப் பார்த்ததும்','உனக்கு முதல்ல','என்ன தோணுச்சு?','யோசிச்சு அழகா','சொல்ல வேண்டாம்.','சட்டுன்னு மனசுல','வந்த அந்த ஒரு','வார்த்தை போதும்.','ஹைமால பேசலாமா?']
assert rules.tokens(' '.join(phrases))==rules.tokens(x['words'])
spans=[[8,61],[70,102],[104,159],[164,192]]
offset=1
n=sum(b-a for a,b in spans)
end=n
ratio=n/end
# The closed lips on ப precede the take's audio. Align picture to speech in each retained range.
# Keep audio sample-accurate and each picture cut at the closest frame.
audio_ms=[[350,2530],[2885,4250],[4315,6620],[6850,8000]]
assert sum(z-a for a,z in audio_ms)==7000
filters=[]
for i,(a,z) in enumerate(spans):
 l,h=audio_ms[i]
 filters += [f'[0:v]trim=start_frame={a-offset}:end_frame={z-offset},setpts=PTS-STARTPTS[v{i}]',f'[0:a]atrim=start_sample={l*48}:end_sample={h*48},asetpts=PTS-STARTPTS,afade=in:d=0.003,afade=out:st={(h-l)/1000-.004}:d=0.004[a{i}]']
filters+=['[v0][v1][v2][v3]concat=n=4:v=1:a=0,fps=24[vout]','[a0][a1][a2][a3]concat=n=4:v=0:a=1,volume=5.8dB[aout]']
tmp=base/'dialogue-master.mov'
if not tmp.exists():
 subprocess.run([ff(),'-nostdin','-n','-v','error','-i',str(src),'-filter_complex',';'.join(filters),'-map','[vout]','-map','[aout]','-c:v','libx264','-crf','11','-preset','veryfast','-threads','4','-pix_fmt','yuv420p','-c:a','pcm_s16le',str(tmp)],check=True)
print('audio',continuous.continuity(ff(),tmp),continuous.silences(ff(),tmp,0,end/24,.10),flush=True)
edges=[round(sum(max(0,min(a*1000,z)-l) for l,z in audio_ms)/1000,2) for a in [0,1.12,1.68,2.97,3.63,4.39,5.18,5.85,6.90,8]]
edges[-1]=end/24
times=[list(pair) for pair in zip(edges,edges[1:])]
picture={'crop':[972,1728,74,190],'cool':0.68}
data=dict(phrases=phrases,times=times,turn=edges[3],emphasis=['பார்த்ததும்','முதல்ல','தோணுச்சு','அழகா','வேண்டாம்','சட்டுன்னு','ஒரு','வார்த்தை','ஹைமால'])
print(data,flush=True)
out=base/'preview/TA01/Tamil.mp4'
out.parent.parent.mkdir(exist_ok=True)
ev=continuous.make(ff(),tmp,out,dict(lang='ta',cues=phrases,emphasis=data['emphasis']),times,data['turn'],0,end/24,1080,[[0,end]],picture=picture)
plan=dict(source=sha(src),picture=picture,audio_ms=audio_ms,nominal_frame_ranges=spans,video_frames=[[a-offset,b-offset] for a,b in spans],source_fps=24,atempo=ratio,intermediate=sha(tmp),target_frames=end)
ev.update(picture=picture,dialogue_edit=plan,source=sha(src),job=job['job_id'],image_job=img['job_id'],version=x['version'],audio=audio_hash(out),camera=rules.CAMERA,cut=ev['cut_seconds'],phrases=phrases,output=out.name,sha256=sha(out),state='Private preview for independent playback review.')
try:rules.proof(ev)
except ValueError as error:
 if ev['duration_review']!='short' or 'short delivery' not in str(error):raise
 ev.update(state='Hold for short duration. Original speech speed, no added material.',hold=str(error))
save(out.parent/'evidence.json',ev)
save(base/'timing.json',{'TA01':data});save(base/'frame-edits.json',{'TA01':plan})
print(ev['energy'],ev['seconds'],flush=True)
