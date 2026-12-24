"""Mix once, preserve the picture and copy the same AAC track to approved layouts."""
from finish import ff,audio_hash
from memory import *
import array,subprocess,sys,importlib.util,tempfile
A=HERE/'approved'
def call(args):
 p=subprocess.run([ff(),'-hide_banner','-nostdin','-loglevel','error','-n',*map(str,args)],capture_output=True)
 if p.returncode:raise RuntimeError(p.stderr.decode()[-900:])
 return p.stdout
def levels(src,start,length):
 a=array.array('h',call(['-ss',start,'-i',src,'-t',length,'-vn','-ar',24000,'-ac',1,'-f','s16le','-']))
 if len(a)<24000*(length-.08):raise ValueError('Short audio')
 return 10*math.log10(sum(x*x for x in a)/len(a)/32768**2)
def mix(src,dest,lang,key,length):
 if key.startswith('bg'):
  from music_rotation import shared_bank
  bank=shared_bank()
  if not bank or key not in bank or lang not in LANG:raise ValueError('Check shared music selection')
  t=bank[key]
 else:
  t=read(A/'music/tracks.json')[key]
  if t['language']!=lang:raise ValueError('Check regional track')
 song=asset_path(t['file'])
 if sha(song)!=t['sha256']:raise ValueError('Track changed')
 start=t['offset'];gain=levels(src,0,length)-levels(song,start,length)-12
 graph=f"[0:a]aresample=48000,aformat=channel_layouts=stereo,asplit=2[d][sc];[1:a]aresample=48000,aformat=channel_layouts=stereo,atrim=duration={length},asetpts=PTS-STARTPTS,highpass=f=72,equalizer=f=2200:t=q:w=1:g=-2,volume={gain}dB,afade=t=in:d=0.035,afade=t=out:st={length-.28}:d=0.28[m];[m][sc]sidechaincompress=threshold=0.08:ratio=1.45:attack=15:release=150[duck];[d][duck]amix=inputs=2:duration=first:normalize=0,alimiter=limit=0.79:level=false:latency=true,atrim=duration={length}[mix]"
 dest.parent.mkdir(exist_ok=True,parents=True)
 call(['-i',src,'-ss',start,'-i',song,'-filter_complex',graph,'-map','0:v:0','-map','[mix]','-c:v','copy','-c:a','aac','-b:a','192k','-movflags','+faststart',dest])
 assert call(['-i',src,'-map','0:v:0','-c','copy','-f','hash','-'])==call(['-i',dest,'-map','0:v:0','-c','copy','-f','hash','-'])
 pcm=array.array('f',call(['-i',dest,'-vn','-ar',192000,'-f','f32le','-']))
 peak=round(20*math.log10(max(map(abs,pcm))),2)
 assert peak<0 and abs(len(pcm)/384000-length)<.055
 return dict(source=sha(src),track=t,level_adjust_db=round(gain,2),peak_db=peak,mix_hash=sha(dest),audio=audio_hash(dest),publication=False)
def mix_planned(src,dest,lang,creative_id,length,run):
 plan=read(Path(run)/'music-plan.json')
 key=plan['picks'][creative_id]
 from music_rotation import shared_bank
 bank=shared_bank()
 if not bank or bank[key]['sha256']!=plan['recordings'][key]:
  raise ValueError('Restore the exact planned recording')
 return mix(src,dest,lang,key,length)

def apply_planned(movie,run,item,evidence):
 """Mix the newly rendered portrait before any playback hashes or QC are issued."""
 plan_file=run/'music-plan.json'
 if not plan_file.exists():
  return  # Preserve the legacy workflow for batches without shared assignments.
 if 'music' in evidence:
  raise ValueError('Music was already applied')
 key=item['id']
 plan=read(plan_file)
 track=plan['picks'][key]
 selection=plan['selection'][key]
 with tempfile.TemporaryDirectory(dir=movie.parent) as folder:
  output=Path(folder)/'mixed.mp4'
  result=mix_planned(movie,output,item['lang'],key,evidence['seconds'],run)
  if (result['track']['sha256']!=plan['recordings'][track]
      or result['track']['mood']!=selection['mood'] or read(plan_file)!=plan):
   raise ValueError('Music assignment changed during editing')
  evidence['music']=dict(key=track,selection=selection,recording=plan['recordings'][track],
                          plan=fingerprint(plan),dry_hash=result['source'],mix_hash=result['mix_hash'],
                          gain_db=result['level_adjust_db'],peak_db=result['peak_db'])
  output.replace(movie)

def verify(file,n,w,h,audio):
 p=subprocess.run([ff(),'-hide_banner','-i',str(file),'-map','0:v:0','-progress','pipe:1','-f','null','-'],capture_output=True,check=True)
 assert f'{w}x{h}' in p.stderr.decode() and int(re.findall(r'frame=(\d+)',p.stdout.decode())[-1])==n
 assert audio_hash(file)==audio
 return dict(file=str(file.relative_to(A)),sha256=sha(file),frames=n,width=w,height=h)
def batch(request=None):
 if request is None:
  p=read(A/'mix-plan.json');items=read(A/'approved.json')['items']
  out=A/'private-01'
 else:
  from music_rotation import local_plan
  from lock_policy import check_current
  p=read(Path(request));name=p['batch']
  if not re.fullmatch('[a-zA-Z0-9_-]+',name):raise ValueError('Bad batch name')
  index={x['serial']:x for x in read(A/'approved.json')['items']}
  items=[index[i] for i in p['serials']]
  slots=[dict(id=str(x['serial']),lang=CODES[x['language']]) for x in items]
  out=A/('review-'+name);out.mkdir(exist_ok=True)
  plan=local_plan(slots,name,p.get('eligible_tracks'))
  plan.update(policy=check_current(),sources=[x['sha256'] for x in items],week=p['week'])
  if not plan['ready']:
   emit(out/'needed.json',plan)
   raise ValueError('Source more tracks for the indicated languages. See '+str(out/'needed.json'))
  record=out/'rotation.json'
  if record.exists() and read(record)!=plan:raise ValueError('Use a fresh batch name for a changed selection')
  if not record.exists():emit(record,plan)
  p['picks']=[plan['picks'][s['id']] for s in slots]
 assert len(items)==len(p['picks'])
 helper=HERE/'tools/export_ratios.py'
 spec=importlib.util.spec_from_file_location('ratio',helper);lib=importlib.util.module_from_spec(spec);spec.loader.exec_module(lib)
 out.mkdir(exist_ok=True);rows=[]
 for x,key in zip(items,p['picks']):
  assert x['owner_decision']=='approved'
  src=HERE/x['file'];assert x['sha256']==sha(src)
  i=x['serial'];label=f"HY_{i:03d}_WEEK_{p['week']}";receipt=out/(label+'.json')
  if receipt.exists():
   row=read(receipt);assert row['mix']['source']==sha(src) and row['music_key']==key
   assert all(sha(A/v['file'])==v['sha256'] for v in row['exports'])
   rows.append(row);continue
  master=out/'9x16'/(label+'_V.mp4')
  info=mix(src,master,CODES[x['language']],key,x['seconds'])
  row=dict(original=x,mix=info,music_key=key,exports=[])
  for ratio,(w,h),suffix in [('9x16',(1080,1920),'V'),('1x1',(1080,1080),'S'),('16x9',(1920,1080),'H')]:
   name=label+'_'+suffix+'.mp4'
   if ratio!='9x16':lib.render(dict(ratio=ratio,number=i,local_file=str(master),sha256=info['mix_hash'],upload_filename=name),ff(),out,{})
   row['exports'].append(verify(out/ratio/name,round(x['seconds']*24),w,h,info['audio']))
  emit(receipt,row);rows.append(row);print(label,info['peak_db'],flush=True)
 emit(out/'index.json',rows)
if __name__=='__main__':batch(sys.argv[1] if len(sys.argv)>1 else None)
