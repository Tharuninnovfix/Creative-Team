"""Version owner decisions without altering any previous snapshot."""
from memory import *
import standard,sys
def stamp():
 return dict(controls=fingerprint(standard.RULES),direction=fingerprint(standard.VISUAL),decisions=sha(HERE/'Corrections.md'))
def check_current():
 p=read(DATA/'active-policy.json')
 if p['stamp']!=stamp() or sha(DATA/'revisions'/p['file'])!=p['sha256']:raise ValueError('Rules changed. Save the owner correction and snapshot before starting new work.')
 return p
def lock(label):
 if not re.fullmatch('[a-z0-9-]+',label):raise ValueError(label)
 dest=DATA/'revisions';dest.mkdir(exist_ok=True)
 ptr=DATA/'active-policy.json'
 record=dict(previous=read(ptr) if ptr.exists() else None,stamp=stamp(),controls=standard.RULES,direction=standard.VISUAL,decisions=(HERE/'Corrections.md').read_text())
 f=dest/(label+'.json')
 with f.open('x') as out:json.dump(record,out,ensure_ascii=False,indent=2)
 emit(ptr,dict(file=f.name,sha256=sha(f),stamp=stamp()))
 return check_current()
if __name__=='__main__':print(lock(sys.argv[1]) if len(sys.argv)>1 else check_current())
