"""Rebuild the ONLY permitted creative source set from the verified Drive sample."""
from build import *
notes="""26|A laugh before the pitch|Listen for the short chuckle and breath after the opener, with a steady window-side selfie. Keep the reaction, discard the availability promise.
30|A smile meets nerves|In the first eight seconds she admits smiling and he admits nerves. His admission changes the next line. Write both sides before deciding which face to show.
34|An actual hesitation|Her list stops on a hesitant transition around 5s. Preserve a useful change of thought. The later identity and feature claims need new evidence.
38|Who broke the silence?|In the first seven seconds she notices silence, he explains it, she asks a specific follow-up. Keep the listening turn. Leave the replacement-partner implication behind.
40|A gesture earns the pause|The raised hand and stop sound meet within the opening 1.3s. Use only if the next words justify interrupting. Discard the unsupported trust claims.
43|Answer the voice off camera|A male question plays while she holds the phone. She takes the frame around 3s and names local talk and cinema gossip. Keep the subjects, remove geographic availability claims.
44|Teasing after a compliment|His relief earns her teasing question and his exaggerated reply. At 10s her face carries the change. Let the next line depend on the previous one.
47|Name the intended listener|A first-person account turns to a named audience toward the end. Locality belongs to the relationship. Do not imply actual matching or invent a testimonial.
49|Knock, then ask|A knocking sound and raised fist come before speech at about 2.7s. The ask becomes a specific everyday check-in. For a shorter cut, overlap gesture and words.
59|Caption stress|The first frames highlight successive words in a stable Telugu line. Use the spoken stress for emphasis and keep complete text legible. Drop the unsupported opening statistic.
63|A message can be the action|An exhale, glance and message sounds carry the scene before an English end line. Useful for message-led formats only. Do not read chat bubbles as spoken dialogue.
64|Two voices, one framing|A tight frame stays with one person while the other answers quietly. The reply mirrors one word with a different meaning. Keep the exchange, avoid unmotivated closeness.
66|Traffic outside, one question inside|The street and autos precede the walking selfie. The crowd makes a simple how-are-you feel scarce. Let the sound and place establish scale before narrowing the question.
67|A friend changes her mind|Two women in a room. Skepticism gives way to a request for details, then a request to share the app. Compress to one objection and one real answer for a short.
68|The chase answers itself|Footsteps lead. By 2.7s she has stopped close and catches her breath. Her first question at about 4.2s explains the viewer’s curiosity. For ten seconds shorten the setup and keep the reversal.
69|An involuntary opening|The shout and breath over the suspended view precede any pitch. Borrow the timing of an unplanned reaction in an ordinary safe setting. Leave the stunt and pricing claim behind.
101|The medium cannot answer|The first thought pits watching against getting a reply. The image moves closer for the invitation. Preserve the change in distance only when the speaker changes intention.
102|The doorstep question|Seated throughout. Two questions turn today’s news into a wish for a listener. A tiny breath separates that thought from the invitation. The voice carries the edit.
103|One word, two meanings|The opening story means a disappearing social post. The next story belongs to two people. One shared word does the work while she stays by the window. Avoid promising all-night access.
104|Give a real choice|She asks a short preference question, pauses, then offers the other options. Keep matching grammatical endings and an audible space to answer. Verify supported channels.
105|An interrupted swipe|A quick sound and forward movement settle into direct address in the first second. A conditional ending softens the pitch. Keep the pause before the possibility.
106|Voice the hesitation|The speaker leans in and acts out the difficulty of starting. The hands punctuate the thought. Use one hesitation and an answer. Drop the guaranteed connection.
107|Name what the hand just did|The thumb gesture makes a tired scrolling hand concrete before the invitation. Retain one gesture and one action. Avoid stacking imperatives.
108|The friend actually helps|At the stove she asks what to do. A chime and an off-screen voice supply a concrete fix around 4–7s. Her expression and the last joke pay it off without a second pitch.
109|A reply changes the verb|A conversational tag question makes room for a short first-person reply. The small lean carries the switch. Same idea family as 101, so count once in an originality test.
110|The list motivates movement|The free-day question becomes choices around 3–6s as locations change. Her personal choice lands the invitation. A single location can carry the same logic."""
pairs={102:'TESSA26-0762 and 0769 • Book 319 p67 • same spoken family',104:'TESSA26-0752 • Telugu section only',105:'TESSA26-1934 • code-switched text',107:'TESSA26-1948 • first Hindi passage',108:'TESSA26-0758 • Book 308 p65 • split speakers'}
def curate():
 pool=group(readcsv(audit/'originals.csv'),'id')
 live=group(get(audit/'drive-check.json')+get(audit/'drive-shorts.json'),'sample')
 blocked={x['sha256'] for x in get(B/'Trials/manifest.json')['entries']}
 cards=[]
 for line in notes.splitlines():
  num,title,lesson=line.split('|');n=int(num);v=live[n];x=pool[v['id']]
  p=Path(x['file']); h=sha(p)
  if not(h==v['sha']==x['sha'] and h not in blocked and p.stat().st_size==v['bytes'] and x['verified']=='True' and p.parent in (R/'haimaf-drive-review/originals',R/'hima-vertical-history/originals')):raise ValueError(num)
  sheet=R/'haimaf-drive-review/evidence'/(x['id']+'.jpg') if n<100 else audit/f'sample-{n}.jpg'
  if not sheet.is_file():raise ValueError(sheet)
  cards.append(dict(key=num,language=x['language'],title=title,lesson=lesson,seconds=float(x['duration']),source=v['title'],drive_id=v['id'],url=v['url'],file=str(p),sheet=str(sheet),sha256=h,pair=pairs.get(n,''),family='reply-to-reels' if n in (101,109) else num,scope='Technique only • no release, face, claims or wording rights'))
 if len(cards)!=26 or len({x['sha256'] for x in cards})!=26:raise ValueError('Unexpected card count')
 save(base/'brain/originals.json',cards)
 print(collections.Counter(x['language'] for x in cards))
if __name__=='__main__':curate()
