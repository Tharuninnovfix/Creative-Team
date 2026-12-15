"""Build a private, read-only proof sheet from verified selections and policy observations."""
from verify_choices import *
def make(path,observations):
 record=json.loads(path.read_text())
 rows=record['approved'];codes={x['code'] for x in rows}
 if not rows or len(rows)!=len(codes) or record['unmarked']+len(rows)!=len(by):raise ValueError("Check selection")
 def card(x):
  k=x['code']
  if x['id']!=by[k]['id'] or x['sha256']!=by[k]['sha256']:raise ValueError(k)
  detail=' · '.join(x['tags']+([x['note']] if x['note'] else []))
  return f'<a href="images/{x["id"]}.webp" target="_blank"><img src="thumb/{k}.jpg" alt="{k}"><b>{k}</b><small>{escape(detail)}</small></a>'
 def section(x):
  if not set(x['examples'])<=codes:raise ValueError('Unapproved example')
  return '<li>'+escape(x['detail'])+' <small>'+escape(' · '.join(x['examples']))+'</small></li>'
 page="""<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>Astra • Approved facial styling</title>
<style>body{background:#f7f6f3;color:#242422;font:17px/1.5 -apple-system,Arial,sans-serif;margin:4% auto;padding:0 5%;max-width:1140px}h1{font-size:clamp(32px,5vw,58px);line-height:1.08;margin:26px 0 14px;letter-spacing:-.045em}h2{margin:36px 0 16px;letter-spacing:-.03em}a{color:#14624d}nav{display:flex;flex-wrap:wrap;gap:18px;font-size:15px}nav b{margin-right:auto;letter-spacing:.18em}p,li{max-width:800px}li{margin:14px 0}.grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(min(165px,40vw),1fr));gap:20px 14px;margin:20px 0 40px}.grid a{display:block;text-decoration:none}.grid b{font-size:14px}.grid small{display:block;overflow-wrap:anywhere}img{border-radius:12px;width:100%;display:block;object-fit:contain;aspect-ratio:1;background:#deddd9}small{color:#686660}</style>
<nav><b>✳ ASTRA</b><a href="Faces.html">Face selector</a><a href="../higgsfield-select-01/Approved.html">55 overall looks</a></nav>"""
 page+=f'<h1>{len(rows)} approved facial looks</h1><small>14 December 2026 · {record["unmarked"]} unmarked · Facial styling only</small>'
 page+='<p>These observations guide original adult presenters. The selections leave wardrobe and video approvals unchanged.</p><ul>'+''.join(map(section,observations))+'</ul>'
 page+='<h2>Your selections</h2><p>Open a photo to see the full preview.</p><div class="grid">'+''.join(map(card,rows))+'</div></html>'
 (here/'Approved.html').write_text(page)
