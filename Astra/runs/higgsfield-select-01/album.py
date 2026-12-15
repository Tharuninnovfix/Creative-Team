from pathlib import Path
import json,hashlib,html
from html import escape
review=json.load(open("../../source/owner-visual-direction.json"))["casting_feedback"]["reference_review"]
assert hashlib.sha256(Path("owner-55.json").read_bytes()).hexdigest()==review["sha256"]
rows=json.load(open("owner-55.json"))['approved']
by={x["code"]:x for x in rows}
def card(c):
 r=by[c]
 full='images/'+r["id"]+'.webp'
 thumb='thumb/'+c+'.jpg'
 assert Path(thumb).is_file() and hashlib.sha256(Path(full).read_bytes()).hexdigest()==r['sha256']
 return f'<a href="{full}" target="_blank"><img alt="{c}" src="{thumb}"><b>{c}</b></a>'
def grid(cs):return '<div class="grid">'+''.join(card(c) for c in cs)+'</div>'
page="""<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Astra • Your 55 approved looks</title>
<style>body{background:#f7f6f3;color:#242422;font:17px/1.5 -apple-system,Arial,sans-serif;margin:4% auto;padding:0 5%;max-width:1140px}h1{font-size:clamp(32px,5vw,60px);line-height:1.08;margin:26px 0 14px;letter-spacing:-.045em}h2{margin:45px 0 16px;letter-spacing:-.03em}a{color:#14624d}nav{display:flex;flex-wrap:wrap;gap:18px;font-size:15px}nav b{margin-right:auto;letter-spacing:.18em}p{max-width:760px}.grid{display:grid;grid-template-columns:repeat(5,1fr);gap:14px;margin:20px 0 40px}.grid a{position:relative;display:block}.grid b{position:absolute;bottom:9px;left:9px;border-radius:6px;padding:3px 7px;background:#161614bf;color:white;font-size:12px}img{border-radius:12px;width:100%;display:block;object-fit:contain;aspect-ratio:9/16;background:#deddd9}small{color:#686660}section{border-top:1px solid #dad8d3;padding-top:8px}@media(max-width:680px){.grid{grid-template-columns:repeat(2,1fr)}}</style>
<nav><b>✳ ASTRA</b><a href="#all">All 55 looks</a><a href="Select.html">Original selector</a><a href="../faces-14/Faces.html">Choose more faces →</a></nav>
<h1>Your 55 approved looks</h1><small>14 December 2026 &nbsp; · &nbsp; 500 images &nbsp; / &nbsp; 55 approved &nbsp; / &nbsp; 445 unmarked &nbsp; / &nbsp; 0 skipped</small>
<p>These observations come from whole-image selections. They guide future styling. The facial review lets you tell us which details matter most. Each new presenter will have a distinct identity.</p>"""
for t,s in zip(['A small, direct smile','Loose waves and natural texture','An open, playful expression','A quieter look at night','Colour and fit'],review['observations']):
 page+='<section><h2>'+t+'</h2><p>'+escape(s['detail'])+'</p>'+grid(s['examples'])+'</section>'
page+='<section id="all"><h2>All 55 selections</h2><p>Open any photo to see the full preview.</p>'+grid(by)+'</section></html>'
Path('Approved.html').write_text(page)
print(len(by),sum(x['date']=='2026-12-14' for x in rows))
