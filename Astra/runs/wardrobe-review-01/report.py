from pathlib import Path
import json,html,collections
rows=json.load(open('wardrobe.json'))
by={x['key']:x for x in rows}
def grid(codes):
 return '<div class="looks">'+''.join(f'<figure><img src="thumb/{k}.jpg" alt="{k}"><figcaption>{k} · {html.escape(by[k]["group"])}</figcaption></figure>' for k in codes)+'</div>'
def counter(state):return collections.Counter(x['group'] for x in rows if x['status']==state)
active=counter('selected');pending=counter('pending')
cuts=''.join(f'<tr><td>{html.escape(group)}</td><td>{active[group]}</td><td>{count}</td></tr>' for group,count in pending.most_common())
assert sum(active.values())==59 and sum(pending.values())==587
page="""<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Astra • Reference library</title>
<style>
*{box-sizing:border-box}body{max-width:1130px;margin:0 auto;background:#f7f6f3;color:#252422;font:16px/1.54 -apple-system,BlinkMacSystemFont,Arial,sans-serif;padding:32px 4% 64px}
h1,h2,h3{letter-spacing:-.035em;line-height:1.1}h1{font-size:clamp(40px,5vw,66px);max-width:900px;margin:34px 0 18px}h2{margin:0 0 20px;font-size:32px}h3{font-size:22px}p{max-width:830px}nav{display:flex;align-items:center;gap:20px;flex-wrap:wrap}nav b{letter-spacing:.16em;margin-right:auto}a{color:#14624d;font-weight:600;text-underline-offset:4px}.cta{background:#155d49;color:white;text-decoration:none;display:inline-block;padding:11px 18px;border-radius:9px}
section{margin-top:40px;padding-top:36px;border-top:1px solid #d6d5cc}small,figcaption{color:#60615a;font-size:13px}.numbers,.looks,.cols{display:grid;grid-template-columns:repeat(3,1fr);gap:16px;margin:25px 0}.numbers a{display:block;text-decoration:none;padding:18px;border-radius:14px;background:white;border:1px solid #dfded9}.numbers b{font-size:37px;display:block;line-height:1.1}.numbers small{display:block;font-weight:400;margin-top:10px}.looks{grid-template-columns:repeat(5,1fr);gap:10px}figure{margin:0}figure img{display:block;width:100%;aspect-ratio:3/4;border-radius:12px;object-fit:contain;background:#e9e6df}figcaption{margin-top:6px}.cols{grid-template-columns:1fr 1fr;gap:34px}
table{border-collapse:collapse;width:100%;font-variant-numeric:tabular-nums;font-size:15px}th,td{padding:8px 4px;text-align:right;border-bottom:1px solid #deddd7}th:first-child,td:first-child{text-align:left}li{margin:0 0 11px}ul{padding-left:20px}.tag{color:#15644c;font-weight:650;letter-spacing:.08em;font-size:12px;text-transform:uppercase}
@media(max-width:720px){.numbers,.cols{grid-template-columns:1fr;gap:10px}.looks{grid-template-columns:repeat(2,1fr)}nav{gap:12px}.numbers b{display:inline;margin-right:14px;font-size:24px}}
</style>
<nav><b>✳ ASTRA</b><a href="Wardrobe.html#history">All selections</a><a class="cta" href="Wardrobe.html#start">Choose outfits →</a></nav>
<h1>137 distinct images<br>across your selections</h1>
<div class="tag">Haima · Private reference review · 14 December 2026</div>
<p>You made 140 selections across three reviews. Three photos appear in two reviews. Each keeps both decisions. One earlier outfit was later excluded and five are on hold.</p>
<div class="numbers"><a href="Wardrobe.html#rotation"><b>65</b>Earlier wardrobe picks<small>59 available · 5 held · 1 excluded</small></a><a href="../higgsfield-select-01/Approved.html"><b>55</b>Overall looks<small>500 shown · 445 unmarked</small></a><a href="../faces-14/Approved.html"><b>20</b>Facial looks<small>138 shown · 118 unmarked</small></a></div>
<p>Three matches by source ID link H220 to R002, H357 to R085 and H364 to R067. The other 72 recent selections have no wardrobe decision. Unmarked images remain neutral. <a href="Wardrobe.html#recent">Review those 72 outfits</a></p>
"""+grid(['R002','R085','R067','H158','F009'])+"""
<section><h2>Where the wardrobe falls short</h2>
<p>The current rotation includes 25 dresses, one kurta and three occasion looks. Of the 59 available references, 19 are night only, 17 are day only and 23 work in either light. That leaves 42 eligible for night scenes before individual fit checks. The allocator also limits saris and favours dresses when counts tie. More pictures alone will not correct the mix.</p>
<div class="cols"><div><table><tr><th>Visible style</th><th>Available</th><th>For review</th></tr>"""+cuts+"""<tr><th>Total</th><th>59</th><th>587</th></tr></table><small>Categories describe the visible clothing. Similar cuts and alternate views can recur. The last column counts reference images, not unique garment designs.</small></div>
<div><h3>What to review next</h3>
<p><a href="Wardrobe.html#start">Start with 30 varied examples.</a> For more variety, choose a few kurta cuts, coordinated sets, evening styles and relaxed night looks. Mark a detail if you only like the sleeve, neckline or drape.</p>
<p>The 587 options include <a href="Wardrobe.html#drive">100 Hima video outfits</a>, <a href="Wardrobe.html#proposal">20 studio suggestions</a>, <a href="Wardrobe.html#archive">395 earlier candidates</a> and <a href="Wardrobe.html#recent">72 from recent selections</a>. Each of the 100 Hima crops has a full-frame view.</p>
<p><a href="Wardrobe.html#held">Six exceptions</a> remain visible. R195 is the excluded turquoise halter. R044 and R068 have limited views. R218 and R352 are pool looks. R300 is similar to R293.</p>
<p>After selection, check each look against its garment reference in the medium and tighter framings. Check the actual neckline, construction, lining, sleeve, colour and drape before motion. Keep the face and wardrobe decisions separate.</p></div></div></section>
<section><h2>What Astra has learned</h2>
<p>Both recent reviews were whole-image choices with no feature tags. The nine patterns below are interpretations. They guide future styling without copying identities.</p>
<div class="cols"><div><h3><a href="../higgsfield-select-01/Approved.html">Five overall styling observations</a></h3><ul><li>Direct gaze with a small, relaxed smile.</li><li>Loose waves that leave the eyes clear.</li><li>Cheeks lifting naturally on a playful line.</li><li>Quiet, readable expressions in darker rooms.</li><li>Colour and a defined neckline framing the face.</li></ul></div>
<div><h3><a href="../faces-14/Approved.html">Four facial observations</a></h3><ul><li>Warm eye contact and a slight asymmetric smile.</li><li>Soft brows, natural lip colour and visible skin texture.</li><li>Room for a full smile when the dialogue calls for it.</li><li>A slight head angle while keeping both eyes visible.</li></ul></div></div>
<p><strong>Earlier visual study</strong> includes <a href="../../References.html">90 annotated examples</a> across grooming (21), expression (17), light (16), glamour (13), pose (12) and gaze (11). The <a href="../../Prompt-study.md">older prompt study</a> found only 17 distinct prompts among 26 complete records. Nine shared one prompt. The remaining 39 records had excerpts only.</p>
<p><strong>Writing and video study</strong> includes <a href="../../Writing.html">79 verified winning scripts</a> with 79 writing notes and 26 original film technique cards. The <a href="../../study/Findings.md">timing study</a> compared 958 short recordings across 12 weeks. Median duration was 7.08 seconds and median detected voice activity was 96.4%. The current eight-second brief still applies.</p>
<p>The larger <a href="../../study/Library.html">video index</a> contains 3,006 exports and 2,952 different file hashes. Its 2,996 draft transcripts include 18 with low confidence. The study records 104 individual listening reviews. These counts overlap. Indexing a file does not mean a person watched it or approved it.</p></section>
<section><h2>How the images were counted</h2>
<table><tr><th>Collection</th><th>Sources</th></tr><tr><td>Higgsfield account image results saved by 30 November</td><td>12,236</td></tr><tr><td>Astra collections, deduplicated within Astra</td><td>2,172</td></tr><tr><td>Shared by the archive and Astra</td><td>−1,451</td></tr><tr><th>Distinct source IDs across these collections</th><th>12,957</th></tr></table>
<p>Astra has 1,000 casting studies, 460 earlier wardrobe images, 100 video crops, 20 wardrobe suggestions, 500 overall looks and 138 facial references. Of those 2,218 entries, 46 repeat a source in another collection. The 65 earlier picks are part of the 460. The 652 wardrobe cards are a review view of existing assets.</p>
<p>The account figure covers the saved archive, not the current live account. Astra files were checked against their saved SHA-256 hashes. The account count checks for a locally available file for each result ID. Alternate renders or uploads can look similar even with separate IDs. Source counts do not represent unique people, outfits or training examples.</p>
<p>Learning here means recorded preferences, prompts, checks and study notes. No model weights were trained.</p>
<nav><a href="Selections.csv">Selection ledger · CSV</a><a href="Sources.csv">Source index · CSV</a><a href="Wardrobe.html#pending" class="cta">Review wardrobe →</a></nav></section></html>"""
Path('Library.html').write_text(page)
