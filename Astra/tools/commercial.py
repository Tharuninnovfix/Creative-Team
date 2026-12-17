"""Commercial caption styles, rendered locally by Astra's existing libass pipeline."""
from brand import spoken_name,caption_name,render
from standard import check

COLORS = dict(te="FF2893", ta="FF278F", kn="63F5CB", ml="52DBE7", hi="FF478C")
HEADER = """[Script Info]
ScriptType: v4.00+
PlayResX: 1080
PlayResY: 1920
WrapStyle: 2
[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Default,Arial,80,&H00FFFFFF,&H00FFFFFF,&H00111111,&H70000000,-1,0,0,0,100,100,0,0,1,3,1,5,50,50,0,1
[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""


def color(rgb):
    return '&H00' + bytes.fromhex(rgb)[::-1].hex().upper() + '&'


def weight(word):
    return sum(.32 if ch in ".,ilI'! " else .93 if ch in 'MWmw@' else
               .74 if ch.isupper() else .57 for ch in word)


def layout(words, size):
    # Fit inside the central 84%, including text outlines.
    def width(row):
        return weight(' '.join(row))
    if len(words) > 1 and width(words)*size > 840:
        split = min(range(1,len(words)), key=lambda j: max(width(words[:j]),width(words[j:])))
        rows = [words[:split],words[split:]]
    else:
        rows = [words]
    size = min(size, int(840/max(map(width, rows))))
    check(size >= 45, 'Roman cue too long. Review phrase boundaries before rendering.')
    return rows, size


def subtitles(item, times, end):
    from finish import clock
    app, lang = caption_name(item['app']), item['lang']
    cues = item['caption_cues']
    check(len(cues)==len(times)==len(item['cues'])==3, 'Check Roman and spoken cue counts')
    for phrases, expected in ((item['cues'], spoken_name(item['app'])), (cues, app)):
        check(all(isinstance(s,str) and s.strip() and '§' not in s for s in phrases), 'Invalid caption phrase')
        check(expected in phrases[-1], 'Closing brand mismatch')
        restored = [*phrases[:2], phrases[-1].replace(expected,'[APP]',1)]
        check(render(restored,expected)==list(phrases), 'Check the single closing invitation')
    if 'roman' in item:
        check(item['roman']==' | '.join(cues),'Roman reading differs from approved script')
    check(all(s.strip() and not any(c in s for c in '{}\\\n\r|[]') for s in [*cues,*item['cues']]), 'Unsafe caption text')
    check(times[0][0]==0 and times[-1][1]==end, 'Cover the whole edit')
    hot, normal = color(COLORS[lang]), color('FFFFFF')
    lines = [HEADER]

    def draw(layer, start, stop, tags, text):
        check(round(100*stop)>round(100*start), 'Caption change below timing precision')
        lines.append(f'Dialogue: {layer},{clock(start)},{clock(stop)},Default,,0,0,0,,{{{tags}}}{text}\n')

    for k, (cue, (a,b)) in enumerate(zip(cues,times)):
        check(a== (times[k-1][1] if k else 0) and a<b<=end, 'Discontinuous cue timing')
        words = cue.split()
        # Keep a multi-word app together and preserve its exact case.
        if k==2:
            left,_,right = cue.partition(app)
            words = (left+'§'+right).split()
            words = [s.replace('§',app) for s in words]
        elif lang in ('ta','hi','kn'):
            words = [w.upper() for w in words]
        base = dict(te=80, ta=88, kn=76, ml=76, hi=86)[lang]
        rows,size = layout(words, base if k<2 else min(78,base))

        # Text only, including the invitation. Outline glyphs for contrast.
        tags = fr'\an5\pos(540,1440)\fs{size}\i{int(lang=="hi")}\bord4\shad2'
        # Highlight movement is decorative. Cue edges use the measured speech times.
        weights = [max(3,len(w)) for w in words]
        cursor = a
        fixed = lang=='te' or (b-a)/len(words)<.105
        indices = [max(range(len(words)),key=weights.__getitem__)] if fixed else range(len(words))
        if fixed and k==2:
            indices=[next(i for i,w in enumerate(words) if app in w)]
        for i in indices:
            stop = b if fixed or i==len(words)-1 else a+(b-a)*sum(weights[:i+1])/sum(weights)
            ix = iter(range(len(words)))
            text = r'\N'.join(' '.join(r'{\c'+(hot if next(ix)==i else normal)+'}'+w
                                      for w in row) for row in rows)
            pulse = r'\fscx96\fscy96\t(0,90,\fscx100\fscy100)' if cursor==a and not fixed else ''
            draw(2,cursor,stop,tags+pulse,text)
            cursor = stop
    return ''.join(lines)
