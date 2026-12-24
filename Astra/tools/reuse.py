"""Copy master text only into a fresh order. Leave every decision behind."""
import argparse
from memory import read,emit,fingerprint,sha
import production as p
from direct import safe,require
import brand


def reuse(source, new, app):
    root = p.REQUESTS/safe(source)
    dest = p.REQUESTS/safe(new)
    old = read(root/'request.json')
    require(old.get('style')==brand.STYLE and old['name']==source,'Use a regional master order')
    app=brand.spoken_name(app)
    require(app.casefold()!=old['app'].casefold(),'Choose a different app')
    parts = sorted(root.glob('*-*/plan.json'))
    drafts = {}
    for file in parts:
        part = file.parent.name
        base,_,_,rows = p.batch(source,part)
        require(rows and not any(r['flags'] for r in rows),'Resolve writing holds first')
        require(rows==read(base/'scripts.json'),'Review the current master text first')
        drafts[part] = sha(base/'draft.txt')
    require(parts and sum(len(read(f)['cards']) for f in parts)==sum(old['split'].values()),'Incomplete plan')
    brief=dict(old,name=new,app=app,limit=p.rules.SECONDS,master=old.get('master',source),drafts=drafts)
    p.start(new,old['audience'],old['objective'],old['split'],app)
    emit(dest/'request.json',brief)
    for f in parts:
        part=f.parent.name
        original=read(f)
        cards=brand.brief_for(dict(production_controls={'voice':'','closing':''},
                                   scripts=original['cards']),app)['scripts']
        target=dest/part
        emit(target/'plan.json',dict(request=fingerprint(brief),cards=cards))
        (target/'draft.txt').write_bytes((f.parent/'draft.txt').read_bytes())
        p.review(new,part)
    return dest


if __name__=='__main__':
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('source')
    cli.add_argument('new')
    cli.add_argument('--app',required=True)
    args=cli.parse_args()
    print(reuse(args.source,args.new,args.app))
