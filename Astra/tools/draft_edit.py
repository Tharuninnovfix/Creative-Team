"""Non-deliverable review edit. Preserve provider audio and all speech holds."""
from finish import *
import standard as rules
def render(path,key,folder):
 b=read(path/'brief.json')
 require(b['stage']=='preview-only','Preview work only')
 index=next(i for i,x in enumerate(b['items']) if x['id']==key);x=b['items'][index]
 image=next(j for j in read(path/'image/results.json') if j['index']==index)
 job=next(j for j in read(path/'video/results.json') if j['index']==index)
 for kind,row in [('image',image),('video',job)]:
  rules.provider(kind,row,True)
  require(row['status']=='completed' and row['job_id']==row['lookup_job_id'],'Check asset identity')
  req=read(path/kind/'reserved.json')['requests'][index]
  require(req['version']==x['version'] and req['id']==key,'Stale draft')
  rules.validate(kind,req['params'])
 require(req['params']['medias'][0]['value']==image['job_id'],'Wrong frame')
 source=path/'video'/Path(job['file_name']).name
 require(source.is_file(),'Missing take')
 timing=read(path/'timing.json')[key] if (path/'timing.json').exists() else {}
 phrases=timing.get('phrases',req['cues'])
 require(rules.tokens(' '.join(phrases))==rules.tokens(x['words']),'Caption wording changed')
 if 'caption_cues' in x:
  require(phrases==req['cues'],'Use reviewed phrase boundaries for Roman captions')
  from controller import route
  _,rows=route(b['scope'].get('writing_request',b['id']))
  row=next(r for r in rows if r['id']==key)
  require(row['version']==x['version'] and row['app']==x['app']==b['app'] and row['caption_cues']==x['caption_cues'],'Stale preview captions')
 times=timing.get('times') or captions.estimate(ff(),source,phrases,0,req['params']['duration'])
 import continuous
 folder.mkdir(exist_ok=True);out=folder/key;movie=out/(LANG[x['lang']]+'.mp4')
 review=path/'frame-edits.json'
 plan=read(review).get(key) if review.exists() else None
 if plan:require(plan['source']==sha(source),'Source changed. Recheck frame edits.')
 width={'720p':720,'1080p':1080}[req['params']['resolution']]
 probe=subprocess.run([ff(),'-hide_banner','-i',str(source),'-frames:v','1','-f','null','-'],capture_output=True,check=True)
 require(f'{width}x{width*16//9}' in probe.stderr.decode(errors='replace'),'Source resolution differs from the quote')
 picture=(plan or {}).get('picture',{})
 evidence=continuous.make(ff(),source,movie,dict(x,cues=phrases,emphasis=timing.get('emphasis')),times,timing.get('turn',times[1][0]),0,req['params']['duration'],width,plan and plan['keep'],picture=picture)
 from private_mix import apply_planned
 apply_planned(movie,path,x,evidence)
 evidence['picture']=picture
 evidence.update(source=sha(source),job=job['job_id'],image_job=image['job_id'],version=x['version'],audio=audio_hash(movie),camera=rules.CAMERA,cut=evidence['cut_seconds'],phrases=phrases,output=movie.name,sha256=sha(movie),state='Private QC edit only. Speech holds retained.')
 emit(out/'evidence.json',evidence)
 return movie
if __name__=='__main__':
 path=RUN/safe(sys.argv[1]);folder=path/safe(sys.argv[2])
 for key in sys.argv[3:]:print(render(path,safe(key),folder))
