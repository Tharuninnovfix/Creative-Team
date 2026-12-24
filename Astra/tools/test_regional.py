"""Offline checks. Synthetic grey frames and noise only. No real approvals or accounts."""
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch
import sys
import brand, production, writer, controller, direct, gate, continuous, finish, standard
from memory import LANG,read,emit,sha,connect

# Short fixtures to exercise alignment, punctuation and the five writing systems.
CASES = {
 'te': ('ఏం చెప్పాలో మర్చిపోయా!|నీ నవ్వు విన్నాక గుర్తొస్తుందేమో.|[APP] లో మాట్లాడదామా?',
        'Em cheppalo marchipoya!|Nee navvu vinnaaka gurthostundemo.|[APP] lo maatlaadadaama?'),
 'ta': ('உனக்கு ஒரு சவால்!|என்னை சிரிக்க வைக்க முடியுமா?|[APP] ல பேசலாமா?',
        'Unakku oru savaal!|Ennai sirikka vaikka mudiyuma?|[APP] la pesalaama?'),
 'kn': ('ಇವತ್ತು ನಿನ್ನ ಸರದಿ!|ನಾನು ಊಹಿಸಿದ್ದು ಸರಿನಾ ಹೇಳು.|[APP] ಅಲ್ಲಿ ಮಾತಾಡೋಣವಾ?',
        'Ivattu ninna saradi!|Naanu oohisiddu sarinaa helu.|[APP] alli maataadonaa?'),
 'ml': ('ഒരു കാര്യം ചോദിച്ചോട്ടെ?|നിനക്കും അതേ സംശയമാണോ?|[APP] ൽ സംസാരിക്കാം.',
        'Oru kaaryam chodichotte?|Ninakkum athe samshayamaano?|[APP] il samsaarikkaam.'),
 'hi': ('तुम्हारी हँसी का राज़ पकड़ लिया!|तुम्हें हँसाने की तरकीब मिल गई।|[APP] पर बात करें?',
        'Tumhari hansi ka raaz pakad liya!|Tumhein hansaane ki tarkeeb mil gayi.|[APP] par baat karein?')
}


def fails(fn,*args):
    try: fn(*args)
    except ValueError: return
    raise AssertionError('Expected a hold')


def check(root, render=False):
    source=Path(__file__).resolve().parents[2]
    for f,digest in read(source/'agent-checksums.json').items():
        assert sha(source/f)==digest,f
    assert connect().execute('select count(*) from sample').fetchone()[0]==10613
    assert standard.SECONDS==10 and standard.EDIT_TARGET_SECONDS==8
    fails(brand.name,'')
    fails(brand.name,'Bad\nname')
    fails(brand.render, ['[APP] here','second','third'],'Demo')
    fails(brand.render, ['one','two','[APP] [APP]'],'Demo')
    fails(brand.render, ['demo here','two','[APP] now'],'Demo')
    fails(brand.resolve, ['one','two','[APP] now'],'One|అవును|[APP] now','Demo')
    if render:
        raw=root/'fixture.mp4'
        finish.run(['-f','lavfi','-i','color=c=0x777777:s=360x640:r=24:d=8','-f','lavfi','-i',
                    'anoisesrc=color=white:amplitude=0.08:duration=8:sample_rate=48000',
                    '-c:v','libx264','-pix_fmt','yuv420p','-c:a','aac',raw])
    with patch.object(production,'REQUESTS',root/'requests'):
        folder=production.start('alpha','Adults','Test',dict.fromkeys(LANG,1),'Test One')
        fixtures={}
        for lang,(text,reading) in CASES.items():
            part=lang+'-001'
            file=folder/part/'draft.txt'
            prefix=file.read_text().split('<title>')[0]
            file.write_text(prefix+'Test '+lang+'|'+text+'\n'+reading+'\n')
            page=production.review('alpha',part)
            assert 'Test One' in page.read_text()
            row=read(file.parent/'scripts.json')[0]
            assert row['callpart']==2 and row['parts']==text.replace('[APP]','Test One').split('|')
            assert row['caption_cues']==reading.replace('[APP]','Test One').split('|')
            assert 'Haima' not in read(folder/(lang+'.json'))['production_controls']['voice']
            fixtures[lang]=row
            assert write_again(row,text,reading)
            x=dict(lang=lang,cues=row['parts'],app=row['app'],caption_cues=row['caption_cues'])
            timing=[[0,2],[2,5],[5,8]]
            for alias in ('Haima', 'HIMA'):
                spoken, visible = brand.resolve(text.split('|'), reading, alias)
                assert 'Haima' in spoken[-1] and 'HIMA' in visible[-1]
                example = dict(x, app=alias, cues=spoken, caption_cues=visible)
                rendered = finish.subtitles(example,timing,8)
                assert 'HIMA' in rendered and 'Haima' not in rendered
                assert r'\p1' not in rendered and 'Dialogue: 0,' not in rendered
                fails(finish.subtitles,dict(example,caption_cues=[*visible[:2],'Haima']),timing,8)
                fails(finish.subtitles,dict(example,cues=[*spoken[:2],'HIMA']),timing,8)
            ass=finish.subtitles(x,timing,8)
            assert r'\p1' not in ass and 'Dialogue: 0,' not in ass
            assert r'\bord4' in ass and r'\u1' not in ass
            assert 'Test One' in ass and 'Haima' not in ass and '[APP]' not in ass
            fails(finish.subtitles,x,[[0,2],[2.1,5],[5,8]],8)
            fails(finish.subtitles,dict(x,caption_cues=['one','two','{Test One}']),timing,8)
            if render:
                out=root/lang/'portrait.mp4'
                proof=continuous.make(finish.ff(),raw,out,x,timing,2,0,8,360)
                standard.proof(proof)
                assert all(p['accent']>=6 for p in proof['caption_pixels'])
                assert 'Test One' in (out.parent/'speech.srt').read_text()
            assert not row['flags'],row['flags']
            print(lang,'PASS')
        import reuse
        second=reuse.reuse('alpha','beta','Second')
        for lang,old in fixtures.items():
            part=lang+'-001'
            row=production.batch('beta',part)[3][0]
            assert row['version']!=old['version'] and row['status']=='pending' and not row['flags']
            assert row['parts'][:2]==old['parts'][:2] and row['parts'][-1]==old['parts'][-1].replace('Test One','Second')
            assert row['caption_cues']==[s.replace('Test One','Second') for s in old['caption_cues']]
            assert (second/part/'draft.txt').read_bytes()==(folder/part/'draft.txt').read_bytes()
        # All approvals here are test doubles confined to a temporary directory.
        with patch.object(direct,'RUN',root/'runs'):
            for n,app in [('alpha','Test One'),('beta','Second')]:
                _,brief,_,rows=production.batch(n,'te-001')
                row=rows[0]
                writer.record(dict(round=row['round'],reviewer='fixture',choices=[
                    dict(id=row['id'],version=row['version'],decision='keep')]),rows,root)
                forms=gate.form(rows)
                q=forms['reviews'][0]
                q.update(dict.fromkeys(gate.FIELDS,'fixture'))
                q.update(dict.fromkeys(gate.FLAGS,True))
                q.update(decision='pass',seconds=7.6,timing_source='stopwatch')
                gate.submit(forms,rows,root)
                selected=read(writer.prepare('test-'+n,[row['id']],root,rows,brief))
                item=selected['items'][0]
                assert selected['app']==app==item['app'] and 'casting' in item
                assert selected['limit']==10 and q['limit']==10
                for seconds in (8.1,9.5,10):gate.validate(dict(q,seconds=seconds),row)
                fails(gate.validate,dict(q,seconds=10.01),row)
                assert writer.valid_selection(item,root)
                item['caption_cues'][0]='Altered'
                assert not writer.valid_selection(item,root)
        bad=second/'te-001/draft.txt'
        bad.write_text(bad.read_text().replace('Test te','Reworded'))
        fails(production.batch,'beta','te-001')
        assert len(controller.inspect_rows('alpha'))==5
        fails(writer.prepare,'hold',['TE01'],root,list(fixtures.values()),read(folder/'request.json'))
        req=read(folder/'request.json')
        emit(folder/'request.json',dict(req,app='Changed'))
        fails(production.batch,'alpha','te-001')


def write_again(row,text,reading):
    spoken,caption=brand.resolve(text.split('|'),reading,'Second')
    assert row['parts'][:2]==spoken[:2] and row['caption_cues'][:2]==caption[:2]
    assert row['parts'][-1].replace('Test One','Second')==spoken[-1]
    assert row['caption_cues'][-1].replace('Test One','Second')==caption[-1]
    return True


if __name__=='__main__':
    with TemporaryDirectory() as tmp:
        check(Path(tmp),'--render' in sys.argv)
    print('PASS • five languages, CTA isolation, original agent hashes and review holds')
