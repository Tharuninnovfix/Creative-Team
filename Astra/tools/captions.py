"""Local speech-pause timing estimates and native-script phrase captions."""
from memory import *
import subprocess, array
from standard import check,VISUAL
HIGHLIGHT_BGR=bytes.fromhex(VISUAL['caption_highlight'].lstrip('#'))[::-1].hex().upper()

def estimate(exe,path,parts,start,end):
 # Use 20 ms energy windows. A pause is timing evidence, never word or language evidence.
 raw=subprocess.run([exe,'-nostdin','-v','error','-ss',str(start),'-t',str(end-start),'-i',str(path),'-map','0:a:0','-ac','1','-ar','16000','-f','s16le','-'],check=True,capture_output=True).stdout
 pcm=array.array('h',raw)
 levels=[math.sqrt(sum(s*s for s in pcm[i:i+320])/320) for i in range(0,len(pcm)-319,320)]
 check(len(levels)>20 and max(levels)>50,'Missing speech signal')
 levels=[sum(levels[max(0,i-1):i+2])/len(levels[max(0,i-1):i+2]) for i in range(len(levels))]
 noise=sorted(levels)[len(levels)//10]; threshold=max(30,min(max(levels)*.14,max(noise*3,max(levels)*.035)))
 voiced=[i for i,x in enumerate(levels) if x>threshold]
 check(len(voiced)>12,'No audible phrases')
 a,z=voiced[0],voiced[-1]+1
 gaps=[(i+1,j) for i,j in zip(voiced,voiced[1:]) if j-i>=6]
 weights=[max(2,len(norm(line))**.75) for line in parts]
 edges=[(a,a)]
 for n in range(1,len(parts)):
  aim=a+(z-a)*sum(weights[:n])/sum(weights)
  lo=edges[-1][1]+12;hi=z-12*(len(parts)-n)
  check(lo<hi,'Too little speech to align')
  candidates=[(l,r) for l,r in gaps if lo<=l<=r<=hi and abs((l+r)/2-aim)<(z-a)*.25]
  if candidates:
   edges.append(min(candidates,key=lambda p:abs(sum(p)/2-aim)-min(35,p[1]-p[0])*.68))
  else:
   i=min(range(lo,hi+1),key=lambda i:abs(i-aim)+levels[i]/max(levels)*36)
   edges.append((i,i))
 edges.append((z,z))
 return [[round(max(0,(a[1]-2 if k==0 else a[1])*0.02),2),round(min(end-start,(b[0]+min(5,b[1]-b[0]))*.02),2)] for k,(a,b) in enumerate(zip(edges,edges[1:]))]

def stamp(t):
 ms=round(t*1000)
 return f'{ms//3600000:02}:{ms//60000%60:02}:{ms//1000%60:02},{ms%1000:03}'
def srt(cues,times):
 return ''.join(f'{i}\n{stamp(a)} --> {stamp(b)}\n{line}\n\n' for i,(line,(a,b)) in enumerate(zip(cues,times),1))
def style(line,lang,emphasis=None):
 words=line.split()
 def weight(s):return sum(1 if unicodedata.category(c)[0]!='M' else .23 for c in s)
 split=None
 if len(words)>1 and weight(line)>18:
  joins={('வீடியோ','கால்'),('వీడియో','కాల్'),('ವಿಡಿಯೋ','ಕಾಲ್'),('വീഡിയോ','കോൾ'),('वीडियो','कॉल')}
  eligible=[i for i in range(1,len(words)) if (words[i-1],words[i]) not in joins]
  split=min(eligible or range(1,len(words)),key=lambda i:abs(weight(' '.join(words[:i]))-weight(' '.join(words[i:]))))
 groups=[words] if split is None else [words[:split],words[split:]]
 widest=max(weight(' '.join(g)) for g in groups)
 size=min({'ta':98,'te':94,'kn':90,'ml':78,'hi':74}[lang],max(45,int(1430/max(1,widest))))
 hot=next((s for s in words if any(b in s for b in ('ஹைமா','హైమా','ಹೈಮಾ','ഹൈമ','हायमा'))),max(words,key=weight))
 if emphasis:
  hot=next((w for w in words if w.strip('.,?!।') in emphasis),hot)
 def highlight(word):
  if word!=hot:return word
  return r'{\1c&H'+HIGHLIGHT_BGR+'&}'+word+r'{\1c&HFFFFFF&}'
 return r'{\fs'+str(size)+'}'+r'\N'.join(' '.join(highlight(word) for word in g) for g in groups)

