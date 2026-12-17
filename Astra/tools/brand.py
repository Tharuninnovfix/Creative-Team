"""Campaign speech and display names. No shared mutable campaign settings."""
import re
import unicodedata

SLOT = '[APP]'
STYLE = 'regional-commercial-v1'


def name(value):
    if not isinstance(value, str) or not 1 <= len(value) <= 60 or value != value.strip():
        raise ValueError('Supply the campaign app name, up to 60 characters.')
    if not any(c.isalpha() for c in value) or any(
        unicodedata.category(c)[0] not in 'LMN' and c not in " .&+'’-_" for c in value
    ):
        raise ValueError('Use a display name without markup or control characters.')
    return value


def spoken_name(app):
    return 'Haima' if name(app).casefold() in ('haima', 'hima') else app


def caption_name(app):
    return 'HIMA' if spoken_name(app) == 'Haima' else app


def render(lines, app):
    """Replace only the final marker. Do not normalize, translate or trim dialogue."""
    app = name(app)
    if len(lines) != 3 or any(not s.strip() or s.strip() != s or
                              any(c in s for c in '\r\n{}\\|<>') for s in lines):
        raise ValueError('Use three clean phrases, one per beat.')
    if [s.count(SLOT) for s in lines] != [0, 0, 1]:
        raise ValueError('Use [APP] exactly once, in the final invitation only.')
    if any('[' in s.replace(SLOT,'') or ']' in s.replace(SLOT,'') for s in lines):
        raise ValueError('Resolve other placeholders first.')
    if re.search(r'(?<!\w)' + re.escape(app) + r'(?!\w)', ' '.join(lines).replace(SLOT,' '), re.I):
        raise ValueError('The campaign name belongs only in the closing slot.')
    return [*lines[:2], lines[-1].replace(SLOT, app)]


def resolve(parts, reading, app):
    roman = reading.split('|')
    if any(any(c.isalpha() and 'LATIN' not in unicodedata.name(c, '') for c in s) for s in roman):
        raise ValueError('Transliterate every phrase into Latin letters.')
    spoken, display = spoken_name(app), caption_name(app)
    if spoken != display:
        # Keep local particles separate so the displayed name stays HIMA.
        roman[-1] = re.sub(r'\[APP\](?=[A-Za-z])', '[APP] ', roman[-1])
    return render(parts, spoken), render(roman, display)


def voice(text, app):
    spoken = spoken_name(app)
    result = text.replace('on Haima.', 'on ' + spoken + '.')
    if spoken == 'Haima' and 'HIGH-maa' not in result:
        result += ' Pronounce Haima as HIGH-maa, with the first syllable rhyming with sky.'
    return result


def brief_for(plan, app):
    from copy import deepcopy
    plan = deepcopy(plan)
    app = name(app)
    controls = plan['production_controls']
    controls['caption_app'] = caption_name(app)
    for field in ('voice', 'closing', 'dialogue'):
        if field in controls:
            controls[field] = voice(controls[field], app)
    if 'language' in plan:
        from commercial import COLORS
        from memory import LANG
        lang = next(key for key, value in LANG.items() if value == plan['language'])
        controls['caption_highlight'] = '#' + COLORS[lang]
    plan['production_controls']['captions'] = 'Use the reviewed Roman reading aligned to the three spoken beats.'
    for i, card in enumerate(plan['scripts']):
        # Master cards can be reused. Never carry over the previous app direction.
        from standard import RULES
        card['owner_direction'] = voice(RULES['dialogue'], app)
        card['closing_task'] = 'Give the listener one reason to respond. Put [APP] once in the third beat only.'
        card['writing'] = dict(
            guide='SKILL.md', app=app, hook='Start mid-conversation with one specific detail.',
            move=('a playful challenge', 'an unexpected reply', 'a familiar habit',
                  'a quiet admission', 'a returned compliment')[i % 5],
            payoff='Let the listener do something specific. Stop after the invitation.',
            reading='Write the same three beats in Latin letters separated by |. Preserve [APP].')
    return plan
