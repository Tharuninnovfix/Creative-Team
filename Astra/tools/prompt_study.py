"""Aggregate the owner's still-image prompt structure without reusing prompt text."""
from memory import *
import statistics
a=Path.home()/'Documents/CREATIVE AUTOMATION'
b=Path.home()/'Documents/INNOVFIX REELS STUDIO/research/wardrobe'
def build():
    full={}
    for page in sorted(a.glob('work/higgsfield-100-reference-*/history-page-*.json')):
        for job in read(page)['items']:
            if job['type']=='image' and job['status']=='completed':
                full[job['id']]=job['params']
    chosen=read(a/'research/wardrobe/owner-selected-20261208/selected-references.json')['records']
    hints={r['job']:r.get('wardrobe_hint') or '' for x in read(b/'asset-index.json') for r in x['sources'] if r['type']=='account result'}
    rows=[];families=defaultdict(list)
    patterns={
     'camera':r'phone|camera|selfie|lens|photograph',
     'framing':r'crop|framing|waist.up|chest.up|close.up|head.to|mid.thigh',
     'explicit_face_shape':r'\b(?:jaw(?:line)?|chin|cheekbones?|face shape|(?:angular|oval|round|rounded|square|oblong|diamond|tapered|heart.shaped) face)\b',
     'expression':r'smil(?:e|ing)|expression|gaze|eye contact|looking (?:at|into|toward)|grin|laugh',
     'fabric':r'\b(?:satin|silk|fabric|cotton|knit|denim|chiffon|lace|weave)\b',
     'light':r'light|exposure|shadow',
     'skin_detail':r'pores|skin texture|skin detail|skin grain',
     'environment':r'background|room|apartment|balcony|kitchen|outdoors',
     'match_language':r'\b(exact|exactly|identical|same|preserve|match)\b'}
    for x in chosen:
        k=x['ref_id'];uid=x['job_id']
        if uid not in full:
            assert hints[uid]
            rows.append(dict(id=k,scope='excerpt'));continue
        params=full[uid];t=params['prompt']
        assert t==x['private_source_prompt']
        families[fingerprint(t)].append(k)
        order=sorted((m.start(),name) for name,rx in patterns.items() if (m:=re.search(rx,t,re.I)))
        rows.append(dict(id=k,scope='full',characters=len(t),first_mentions=[n for _,n in order],image_inputs=len(params.get('input_images') or [])))
    fs=[r for r in rows if r['scope']=='full']
    result=dict(archive_job_count=len(full),old_image_jobs=len(hints),old_excerpt_count=sum(bool(q) for q in hints.values()),full_count=len(fs),excerpt_count=len(rows)-len(fs),unique_full=len(families),median_length=statistics.median(r['characters'] for r in fs),repeated_groups=[g for g in families.values() if len(g)>1],mentions=Counter(n for r in fs for n in r['first_mentions']),rows=rows)
    emit(DATA/'prompt-study.json',result)
    print({k:v for k,v in result.items() if k!='rows'})
if __name__=='__main__':build()
