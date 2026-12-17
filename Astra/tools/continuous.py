"""One shared editor for previews and production. Times in seconds relative to the trimmed source."""
from memory import *
import standard,subprocess,captions
from standard import check
FPS=24
def silences(exe,source,start,end,threshold=.21):
 p=subprocess.run([exe,'-nostdin','-v','info','-ss',str(start),'-i',str(source),'-t',str(end-start),'-vn','-af',f'silencedetect=n=-35dB:d={threshold}','-f','null','-'],capture_output=True,check=True)
 log=p.stderr.decode(errors='replace')
 a,b=([float(x) for x in re.findall('silence_'+s+r': ([\d.]+)',log)] for s in ['start','end'])
 return [(l,min(r,end-start)) for l,r in zip(a,b) if r>l and l<end-start and r-l>=(.1 if l<.015 else .21)]
def continuity(exe,output):
 import array
 pcm=array.array('h',subprocess.run([exe,'-v','error','-i',str(output),'-vn','-ac','1','-ar','16000','-f','s16le','-'],check=True,capture_output=True).stdout)
 energy=[math.sqrt(sum(i*i for i in pcm[j:j+160])/160) for j in range(0,len(pcm)-159,160)]
 active=[i for i,x in enumerate(energy) if x>32768*10**(-35/20)]
 check(len(active)>1,'Silent or inaudible master')
 return dict(first_ms=10*active[0],longest_low_ms=max(b-a-1 for a,b in zip(active,active[1:]))*10,tail_ms=(len(energy)-1-active[-1])*10)
def surplus(words,target):
 # Timed words must be independently heard. Only drop extra adjacent copies.
 expected=standard.tokens(target);kept=[];drop=[];last=0
 for row in words:
  s,e,t=row[:3];w=standard.tokens(t)
  check(len(w)==1 and last<=s<e,'Check heard word intervals');last=e
  kept.append(w[0])
 if kept==expected:return []
 i=j=0
 while i<len(kept):
  if j<len(expected) and kept[i]==expected[j]:i+=1;j+=1;continue
  n=next((n for n in range(min(5,j,len(kept)-i),0,-1) if kept[i:i+n]==expected[j-n:j]),0)
  check(n and all(len(t)>3 and t[3] is True for t in words[i:i+n]),'Hold substitution, missing speech or unconfirmed repetition')
  drop.append((words[i][0],words[i+n-1][1]));i+=n
 check(j==len(expected),'Missing words')
 return drop
def spans(duration,quiet,extra):
 end=round(duration*FPS);cuts=[]
 for a,b in quiet:
  left=0 if a<=.015 else int(a*FPS)+2
  right=end if b>=duration-.03 else math.ceil(b*FPS)-1
  if left<right:cuts.append((left,right))
 for a,b in extra:
  check(0<=a<b<=duration and round(b*FPS)>round(a*FPS),'Invalid repair')
  cuts.append((round(a*FPS),round(b*FPS)))
 keep=[];pos=0
 for a,b in sorted(cuts+[(end,end)]):
  if a>pos:keep.append([pos,a])
  pos=max(pos,b)
 check(keep and min(b-a for a,b in keep)>=2,'Inspect isolated frames at the edit')
 return keep
def remap(keep,seconds):
 return sum(max(0,min(seconds*FPS,b)-a) for a,b in keep)/FPS
def picture_filters(settings):
 if not settings:return ''
 check(set(settings)<= {'crop','cool'},'Unknown picture setting')
 filters=[]
 if 'crop' in settings:
  w,h,left,top=settings['crop']
  check(all(type(i)==int and i>=0 and i%2==0 for i in (w,h,left,top)) and w>=540 and 16*w==9*h and left+w<=1080 and top+h<=1920,'Invalid portrait crop')
  filters.append(f'crop={w}:{h}:{left}:{top}')
 cool=settings.get('cool',0)
 check(type(cool) in (int,float) and 0<=cool<=1,'Check white balance')
 if cool:
  filters.append(f'colorbalance=rs={-.03*cool}:bs={.04*cool}:rm={-.065*cool}:bm={.09*cool}:rh={-.04*cool}:bh={.075*cool}:pl=1,format=yuv420p')
 return ','.join(filters)+',' if filters else ''
def make(exe,raw,output,x,times,turn,start,end,width,manually_kept=None,extra=(),picture=None):
 from finish import subtitles,run
 length=end-start;h=width*16//9
 check(len(times)==len(x['cues']) and 0<turn<length and all(0<=a<b<=length for a,b in times) and all(b<=c for (_,b),(c,_) in zip(times,times[1:])),'Invalid source timing')
 keep=manually_kept or spans(length,silences(exe,raw,start,end,.10),extra)
 check(all(0<=a<b<=round(length*FPS) for a,b in keep) and all(b<=c for (_,b),(c,_) in zip(keep,keep[1:])),'Overlapping retained frames')
 duration=remap(keep,length+1);cut=remap(keep,turn)
 check(.1<cut<duration-.1,'Place the turn within spoken material')
 edges=[0]+[round(remap(keep,a),2) for a,_ in times[1:]]+[round(duration,2)]
 intervals=list(map(list,zip(edges,edges[1:])))
 check(all(b-a>=.24 for a,b in intervals),'Unreadably short caption. Regroup the words.')
 check(all(remap(keep,b)-remap(keep,a)>.08 for a,b in times),'Missing spoken cue')
 dest=output.parent;dest.mkdir(parents=True,exist_ok=False)
 (dest/'speech.ass').write_text(subtitles(x,intervals,edges[-1]))
 (dest/'speech.srt').write_text(captions.srt(x.get('caption_cues',x['cues']),intervals))
 n=len(keep);g=[f'[0:v]fps={FPS},setpts=PTS-STARTPTS,split={n}'+''.join(f'[v{i}]' for i in range(n)),f'[0:a]aresample=48000,asetpts=PTS-STARTPTS,asplit={n}'+''.join(f'[a{i}]' for i in range(n))]
 for i,(a,b) in enumerate(keep):
  g.extend([f'[v{i}]trim=start_frame={a}:end_frame={b},setpts=PTS-STARTPTS[vv{i}]',f'[a{i}]atrim=start_sample={a*2000}:end_sample={b*2000},asetpts=PTS-STARTPTS,afade=in:d=0.003,afade=out:st={(b-a)/FPS-.004}:d=0.004[aa{i}]'])
 g.append(''.join(f'[vv{i}][aa{i}]' for i in range(n))+f'concat=n={n}:v=1:a=1[pic][audio]')
 # One four-frame ease-out between two framings. Scale before captions.
 first=round(cut*FPS)
 z=f"1+0.125*(1-pow(1-clip((in-{first}+1)/4,0,1),3))"
 g.append(f"[pic]fps={FPS},{picture_filters(picture)}scale={width}:{h}:flags=lanczos,setsar=1,zoompan=z='{z}':x='iw/2-iw/zoom/2':y='(ih-ih/zoom)*0.30':d=1:fps={FPS}:s={width}x{h},setsar=1,split=2[clean][base]")
 g.append('[base]ass=speech.ass:shaping=complex[final]')
 # Compare decoded delivery frames to the same picture without subtitles. Include frame zero.
 frames=[0]+[int((a+b)/2*FPS) for a,b in intervals]
 select="select='"+'+'.join(f'eq(n,{i})' for i in frames)+"',scale=360:640,format=gray"
 g.append('[clean]'+select+'[proof]')
 with tempfile.TemporaryDirectory() as td:
  ref=Path(td)/'blank.gray'
  run(['-ss',start,'-i',raw.resolve(),'-filter_complex_threads','3','-filter_complex',';'.join(g),'-map','[final]','-map','[audio]','-c:v','libx264','-crf','15','-preset','fast','-threads','4','-pix_fmt','yuv420p','-movflags','+faststart','-c:a','aac','-b:a','192k',output.resolve(),'-map','[proof]','-fps_mode','passthrough','-f','rawvideo',ref],dest)
  proof=pixel_check(exe,output,select,ref.read_bytes(),frames,x['lang'] if 'caption_cues' in x else None)
 gaps=silences(exe,output,0,duration,.10)
 check(not gaps,'Late hook or remaining pause above 210 ms. Listen and recut. '+str(gaps))
 analysis=continuity(exe,output)
 check(analysis['first_ms']<=100 and analysis['longest_low_ms']<=210 and analysis['tail_ms']<=210,'Recheck low-level audio and edit boundaries '+str(analysis))
 return dict(zoom=dict(frame=first,frames=4,factor=1.125),duration_review='short' if duration<7 else 'target',energy=analysis,kept_frames=keep,source_fps_normalized=FPS,seconds=round(duration,5),cut_seconds=round(cut,5),times=intervals,caption_pixels=proof,quiet_over_210ms=gaps,repeat_cuts=list(extra))
def pixel_check(exe,output,select,ref,frames,style=None):
 real=subprocess.run([exe,'-v','error','-i',str(output),'-vf',select,'-fps_mode','passthrough','-f','rawvideo','-'],capture_output=True,check=True).stdout
 size=360*640;check(len(real)==len(ref)==size*len(frames),'Missing caption check frames')
 rgb=subprocess.run([exe,'-v','error','-i',str(output),'-vf',select.replace('format=gray','format=rgb24'),'-fps_mode','passthrough','-f','rawvideo','-'],capture_output=True,check=True).stdout
 check(len(rgb)==3*len(real),'Missing colour check frames')
 result=[]
 for i,frame in enumerate(frames):
  lo=i*size+360*350;hi=i*size+360*526
  white=sum(1 for a,b in zip(real[lo:hi],ref[lo:hi]) if a>180 and a-b>48)
  outline=sum(1 for a,b in zip(real[lo:hi],ref[lo:hi]) if a<85 and b-a>42)
  pink=sum(1 for j in range(lo,hi) if rgb[3*j]>165 and rgb[3*j]-rgb[3*j+1]>54 and rgb[3*j+2]-rgb[3*j+1]>19 and abs(real[j]-ref[j])>12)
  bright=white+sum(1 for j in range(lo,hi) if real[j]<=180 and rgb[3*j]>165 and rgb[3*j]-rgb[3*j+1]>54 and rgb[3*j+2]-rgb[3*j+1]>19 and real[j]-ref[j]>48)
  check(bright+outline>120 and max(bright,outline)>75,'Missing burned caption at frame '+str(frame))
  if style in ('kn','ml'):
   # Verify the requested mint / teal accent against the uncaptioned control.
   from commercial import COLORS
   target=bytes.fromhex(COLORS[style])
   accent=sum(1 for j in range(lo,hi) if abs(real[j]-ref[j])>12 and
              all(abs(rgb[3*j+k]-target[k])<48 for k in range(3)))
   check(accent>=6,'Missing regional accent at frame '+str(frame))
  else:
   accent=pink
   check(pink>=6,'Missing pink caption highlight at frame '+str(frame))
  result.append(dict(frame=frame,bright=bright,dark=outline,pink=pink,accent=accent))
 return result

