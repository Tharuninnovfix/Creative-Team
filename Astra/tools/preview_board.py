"""Build an offline review page for a single private draft batch."""
from memory import *
from direct import safe, require
from html import escape
import sys
from urllib.parse import quote
def board(run):
 path=HERE/'runs'/safe(run);b=read(path/'brief.json')
 require(b['stage']=='preview-only','Use the production desk for final cuts')
 results=read(path/'results.json')
 shots={x['id']:x for x in read(path/'direction.json')['items']}
 verdicts=read(path/'preview-qc.json')['reviews'] if (path/'preview-qc.json').exists() else []
 notes={x['id']:x for x in verdicts}
 html='''<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Astra · Demo review</title><style>
*{box-sizing:border-box}body{background:#f6f4ee;color:#183a30;font:16px/1.55 system-ui;margin:32px auto;width:min(94%,1120px)}
h1,h2{font:normal clamp(32px,5vw,52px) Georgia;margin:8px 0}h2{font-size:30px}header,nav{display:flex;gap:14px;align-items:center;justify-content:space-between;flex-wrap:wrap}
a{color:inherit;text-decoration-thickness:1px;text-underline-offset:4px}small{font-size:11px;text-transform:uppercase;letter-spacing:.13em;font-weight:bold}
nav{justify-content:flex-start;margin:24px 0}article{display:grid;grid-template-columns:minmax(220px,32%) 1fr;align-items:center;background:white;border:1px solid #d8e0d6;border-radius:20px;overflow:hidden;margin:20px 0;padding:18px;gap:24px}
video{background:#16392e;width:100%;aspect-ratio:9/16;border-radius:12px}section{padding:14px}blockquote{margin:18px 0;font-size:21px;line-height:1.8}aside{border-radius:12px;padding:14px;background:#edf2df}p{max-width:72ch}summary{cursor:pointer}
@media(max-width:690px){article{grid-template-columns:1fr;gap:4px}section{padding:0}video{max-height:68vh}}
</style><header><b>ASTRA &nbsp; / &nbsp; '''+escape(b['app'])+'''</b><a href="../../Production.html">Production desk</a></header>
<h1>Five ways to ask for a call</h1><small>Private previews · 480p · 10 seconds each</small><p>Listen for the exact invitation and watch whether the turn in the dialogue lands. These are AI-reviewed scripts. The text is the intended script. Some words in the audio differ. Human approval is pending.</p>'''
 html+='<nav>'+''.join('<a href="#'+x['id']+'">'+LANG[x['lang']]+'</a>' for x in b['items'])+'</nav>'
 for j in sorted(results,key=lambda j:j['index']):
  x=b['items'][j['index']];k=x['id'];lang=x['lang'];shot=shots[k]
  script=read(HERE/'writing'/'requests'/run/(lang+'-001')/'scripts.json')[0]
  require(script['version']==x['version'],'Version mismatch')
  file=path/Path(j.get('file_name') or 'no-video').name
  vid='<video controls playsinline preload="metadata" src="'+quote(file.name)+'"></video>' if file.is_file() else '<p>See the Higgsfield gallery in the chat. Job status · '+escape(j['status'])+'</p>'
  if file.is_file():
   vid='<div>'+vid+'<a href="'+quote(file.name)+'" download="'+LANG[lang]+'-'+k+'.mp4">Save '+LANG[lang]+' MP4</a></div>'
  html+='<article id="'+k+'">'+vid+'<section><small>'+LANG[lang]+' / '+k+'</small><h2>'+escape(script['title'])+'</h2><blockquote lang="'+lang+'">'+'<br>'.join(map(escape,script['parts']))+'</blockquote><details><summary>Roman reading</summary>'+escape(script['roman'])+'</details><p>'+escape(shot['edit'])+'</p>'
  if k in notes:html+='<aside><small>Preview QC · '+escape(notes[k]['decision'])+'</small><br>'+escape(notes[k]['note'])+'</aside>'
  html+='<p><a href="../../writing/requests/'+run+'/'+lang+'-001/Writing.html">Review this script</a></p></section></article>'
 dest=path/'Review.html';dest.write_text(html+'</html>');return dest
if __name__=='__main__':print(board(sys.argv[1]))
