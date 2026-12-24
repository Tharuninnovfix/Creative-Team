"""Offline integration check. Isolated decisions, grey frames and noise. No network."""
import sys
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch
from memory import read, emit, sha, LANG, HERE
import controller as c, production as p, writer as w, gate, direct as d
import delivery as jobs, finish, standard, commercial
from test_regional import CASES, fails

sys.path.insert(0,str(HERE/'dashboard'))
import register, server


def enroll(home, name, part, row, brief):
    # These test doubles never touch the real decision journal.
    key=row['id']
    w.record(dict(round=row['round'],reviewer='fixture',choices=[
        dict(id=key,version=row['version'],decision='keep')]),[row],home)
    form=gate.form([row])
    q=form['reviews'][0]
    q.update(dict.fromkeys(gate.FIELDS,'fixture '+key))
    q.update(dict.fromkeys(gate.FLAGS,True))
    q.update(decision='pass',seconds=7.6,timing_source='stopwatch')
    gate.submit(form,[row],home)
    chosen=read(w.prepare(name,[key],home,[row],brief))
    x=chosen['items'][0]
    x.update(space='test',first_frame='test',first='look',change='smile nod',
             beats=[[1,'look'],[2,'smile'],[3,'nod']])
    chosen['agents']=dict(writing=c.production_clearance(part,[row],[key]),
                          direction=c.agent(c.ROLES[2]),director_note='fixture')
    c.approve_direction(chosen)
    with patch.object(w,'HOME',home):
        return gate.compile_run(chosen)


def media(path,key,kind,order,src):
    quote=read(jobs.preflight(path,key,order,kind))
    model=quote['packet']['params']['model']
    assert model==standard.MODELS[kind]
    quote.update(live_schema_checked=True,authorization='fixture',estimate_receipt='fixture',credits=0,approved_cap=0)
    jobs.reserve(path,key,kind,quote)
    job='fixture-'+kind+'-'+key
    jobs.bind(path,key,kind,job)
    receipt=dict(model=model,job=job,file=str(src),sha256=sha(src),status='completed',
                 provider_receipt='fixture',settings_verified=True)
    return read(jobs.receive(path,key,kind,receipt))


def simulate(path,row,index):
    item=read(path/'brief.json')['items'][0]
    key=item['id']
    order=read(path/'order-form.json')
    assert order['store_display']==order['campaign_spelling']==row['app']
    order.update(product_evidence='fixture',owner_receipt='fixture',brand_confirmation='fixture')
    fails(jobs.packet,path,key,dict(order,campaign_spelling='Wrong'),'image')
    raw=path/'test.mp4'
    image=path/'test.png'
    finish.run(['-f','lavfi','-i',f'color=c=0x{(0x60+10*index)*0x010101:06x}:s=360x640:r=24:d=10',
                '-f','lavfi','-i','anoisesrc=amplitude=0.08:duration=10:sample_rate=48000',
                '-c:v','libx264','-pix_fmt','yuv420p','-c:a','aac',raw])
    finish.run(['-i',raw,'-frames:v','1',image])
    video=media(path,key,'image',order,image)
    proof=video['stills'][key]
    proof.update(reviewer='fixture',comparison='fixture',visible_detail='fixture')
    proof.update({k:True for k,v in proof.items() if v is False})
    prompt=jobs.packet(path,key,video,'video')['params']['prompt']
    assert ('Haima' in prompt)==(row['app']=='Haima')
    assert '[APP]' not in prompt and prompt.endswith(' '.join(row['parts']))
    spec=media(path,key,'video',video,raw)
    end=10 if index%2 else 8
    spec.update(heard_by='fixture',clean_text_free=True,times=[[0,2],[2,5],[5,end]],out=end,
                transcript=' '.join(row['parts']),heard_cues=row['parts'],pronunciation_ok=True,
                brand_ok=True,clean_ending=True,no_extra_speech=True,pronunciation_note='fixture')
    playback=jobs.edit(path,key,spec)
    cut=playback.parent
    e=read(cut/'evidence.json')
    assert abs(e['seconds']-end)<.05
    if (path/'music-plan.json').exists():
        assert e['music']['mix_hash']==sha(cut/'portrait.mp4')
        assert e['music']['dry_hash']!=e['music']['mix_hash']
    if row['app']=='Haima':
        assert e['caption_app']=='HIMA' and 'HIMA' in e['caption_cues'][-1]
        assert 'Haima' in e['spoken_cues'][-1]
    assert e['caption_cues']==row['caption_cues'] and e['spoken_cues']==row['parts']
    assert all(m['accent']>=6 for m in e['caption_pixels'])
    assert (cut/'speech.srt').read_text().splitlines()[2::4]==row['caption_cues']
    qc=read(cut/'final-qc-form.json')
    qc.update(dict.fromkeys([*standard.EDIT_FLAGS,*standard.PLAYBACK_CHECKS],True))
    qc.update(agent=c.agent(c.ROLES[3]),decision='pass',seen=True,heard=True,note='fixture',
              heard_cues=row['parts'],pronunciation_ok=True,brand_ok=True,clean_ending=True,
              no_extra_speech=True,pronunciation_note='fixture',two_framings=True,caption_match=True,
              lip_sync=True,styling_note='fixture')
    emit(cut/'final-qc.json',dict(qc,caption_app='Wrong'))
    fails(c.check_screen,cut,e)
    emit(cut/'final-qc.json',qc)
    edit=read(playback)
    edit.update(editor='second fixture',playback_notes='fixture',**dict.fromkeys(finish.checks,True))
    emit(playback,edit)
    jobs.playback(path,key,spec['attempt'])
    master=cut/'portrait.mp4'
    digest=sha(master)
    # Register the test portrait directly, without an external music track.
    qc.update(full_script_reviewed=True,id=key,version=spec['version'],mix_hash=digest)
    emit(path/'test-review.json',dict(agent=qc['agent'],reviews=[qc]))
    entry=dict(id=key,stem='TEST_'+key,lang=item['lang'],words=spec['transcript'],note='fixture',
               version=spec['version'],report='test-review.json',gate='Ready',master=str(master.relative_to(path)))
    assert register.register(path.name,[entry])==1
    request=dict(action='approve_and_submit',items=[dict(id=key,hash=digest)])
    queue=server.apply(request)
    server.process(queue)
    assert server.listing()['items'][0]['status']=='Folder needed'
    files=read(path/'delivery'/key/digest/'verified.json')['files']
    assert {(f['width'],f['height']) for f in files}=={(1080,1920),(1080,1080),(1920,1080)}
    assert len(files)==3 and all(f['frames']==end*24 for f in files) and len({f['audio'] for f in files})==1
    print(key, 'PASS • verified captions, stale CTA hold, independent review and all three exports',flush=True)


def preview(folder, handoff):
    import casting, draft_edit
    from memory import fingerprint
    rows=c.inspect_rows('audit')
    reviews=[dict(id=r['id'],version=r['version'],decision='pass',note='fixture') for r in rows]
    emit(folder/'script-qc.json',dict(writer=c.foreground_writer(),reviewer=c.agent(c.ROLES[1]),reviews=reviews))
    name='dry-preview'
    path=c.cast(name,dict(purpose='preview',name=name,permission='temporary fixture only',
                          human_approval=False,writing_request='audit',ids=[r['id'] for r in rows]))
    brief=read(path/'brief.json')
    items=[]
    for x in brief['items']:
        still=' '.join([standard.STILL,x['cast'],x['wardrobe'],casting.profile_direction(x)])
        motion=' '.join([standard.GUIDE,handoff['voice'],x['words']])
        items.append(dict(id=x['id'],version=x['version'],motion=motion,still=still,camera=standard.CAMERA))
    emit(path/'direction.json',dict(agent=c.agent(c.ROLES[2]),items=items))
    stills=c.packets(name)
    image=path/'image'
    image.mkdir()
    emit(image/'reserved.json',dict(requests=stills))
    results=[]
    proofs=[]
    fields='distinct adult fit mouth_clear light continuity optical_detail hands_and_teeth fabric_edges light_consistent'.split()
    for i,r in enumerate(stills):
        job='test'+str(i)
        results.append(dict(job_id=job,index=i,status='completed',lookup_job_id=job,model=standard.MODELS['image']))
        proof=dict.fromkeys(fields+list(standard.PORTRAIT_CHECKS),True)
        proof.update(job=job,comparison='fixture',version=r['version'],still_digest=fingerprint(r['params']['prompt']))
        proofs.append(proof)
    emit(image/'results.json',results)
    emit(path/'approved-stills.json',proofs)
    videos=c.packets(name,'video')
    assert len(videos)==5 and all(('Haima' in v['params']['prompt'])==(handoff['app']=='Haima') for v in videos)
    video=path/'video'
    video.mkdir()
    emit(video/'reserved.json',dict(requests=videos))
    raw=video/'test.mp4'
    finish.run(['-f','lavfi','-i','color=c=0x777777:s=720x1280:r=24:d=10',
                '-f','lavfi','-i','anoisesrc=amplitude=0.08:duration=10:sample_rate=48000',
                '-c:v','libx264','-pix_fmt','yuv420p','-c:a','aac',raw])
    emit(video/'results.json',[dict(index=0,status='completed',job_id='fixture',lookup_job_id='fixture',
                                    file_name=raw.name,model=standard.MODELS['video'])])
    key=rows[0]['id']
    emit(path/'timing.json',{key:dict(times=[[0,2],[2,5],[5,10]])})
    out=draft_edit.render(path,key,path/'trial')
    if (path/'music-plan.json').exists():
        assert read(out.parent/'evidence.json')['music']['mix_hash']==sha(out)
    assert (out.parent/'speech.srt').read_text().splitlines()[2::4]==rows[0]['caption_cues']
    brief['items'][0]['caption_cues'][0]='stale'
    emit(path/'brief.json',brief)
    fails(draft_edit.render,path,key,path/'wrong')
    print('PASS • preview packets for five languages, 720p edit, stale captions rejected')


def run(root, app='Test One'):
    home=root/'writing'
    runs=root/'runs'
    runs.mkdir()
    with patch.object(p,'REQUESTS',home/'requests'),patch.object(d,'RUN',runs),patch.object(server,'RUNS',runs):
        folder=p.start('audit','Adults','test',dict.fromkeys(LANG,1),app=app)
        handoff=read(folder/'handoff.json')
        assert set(handoff['specialists'])=={f.stem for f in (HERE.parent/'.codex/agents').glob('*.toml')}
        if app=='HIMA':
            assert handoff['app']=='Haima' and handoff['caption_app']=='HIMA'
            assert 'HIGH-maa' in handoff['voice']
        else:
            assert 'Haima' not in str(handoff)
        for i,(lang,(speech,roman)) in enumerate(CASES.items()):
            part=lang+'-001'
            base=folder/part
            controls=read(folder/(lang+'.json'))['production_controls']
            assert controls['caption_highlight']=='#'+commercial.COLORS[lang]
            if app=='HIMA':
                assert controls['caption_app']=='HIMA'
            else:
                assert 'Haima' not in str(controls) and 'Haima' not in (base/'plan.json').read_text()
            draft=base/'draft.txt'
            prefix=draft.read_text().split('<title>')[0]
            draft.write_text(prefix+'fixture '+lang+'|'+speech+'\n'+roman+'\n')
            p.review('audit',part)
            _,brief,_,rows=p.batch('audit',part)
            row=rows[0]
            assert not row['flags']
            emit(base/'script-qc.json',dict(writer=c.foreground_writer(),reviewer=c.agent(c.ROLES[1]),
                 reviews=[dict(id=row['id'],version=row['version'],decision='pass',note='fixture')]))
            path=enroll(home,'audit-'+lang,base,row,brief)
            with patch.object(w,'HOME',home):
                simulate(path,row,i)
        preview(folder,handoff)


if __name__=='__main__':
    with TemporaryDirectory() as tmp:
        run(Path(tmp),'HIMA' if '--hima' in sys.argv else 'Test One')
