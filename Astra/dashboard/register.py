"""Register checked, finished MP4s in an Astra batch. No owner approvals or uploads."""
from pathlib import Path
import argparse,json,re
import server,ratio
def register(batch,entries):
    if not re.fullmatch('[a-zA-Z0-9_-]+',batch):raise ValueError('Batch name')
    server.BATCH=server.RUNS/batch
    root=server.BATCH
    if root.resolve().parent!=server.RUNS.resolve():raise ValueError('Invalid batch')
    f=root/'review.json'
    data=server.index() if f.exists() else {}
    seen=set()
    for item in entries:
        x=item.copy();key=x['id']
        if key in seen or not re.fullmatch('[a-zA-Z0-9_-]+',key):raise ValueError('Duplicate or invalid ID')
        seen.add(key)
        if not re.fullmatch('[a-zA-Z0-9_-]+',x['stem']):raise ValueError('Check serial')
        for field in ['version','lang','words','note','report']:
            if not x.get(field):raise ValueError('Missing '+field)
        report=json.loads(server.safe(x['report']).read_text())
        if report['agent']['role']!='astra_final_qc':raise ValueError('Independent review required')
        review=next(r for r in report['reviews'] if r['id']==key and r['version']==x['version'])
        if x['gate']=='Blocked':
            if review['decision']!='hold' or x.get('master'):raise ValueError('Check blocked record')
            x.update(hash=x['version'],master='',seconds=0)
        else:
            master=server.safe(x['master'])
            if master.suffix.lower()!='.mp4':raise ValueError('A finished MP4 is required')
            media=ratio.check(master,1080,1920)
            if media['sha256']!=review.get('mix_hash'):raise ValueError('Review the actual mix')
            x.update(hash=media['sha256'],seconds=media['seconds'])
            if x['gate'] not in ['Ready','Native check','Hold']:raise ValueError('Invalid gate')
            if x['gate']!='Hold':server.validate(x)
        data[key]=x
    if len(set(x['stem'] for x in data.values()))!=len(data):raise ValueError('Duplicate serial')
    ratio.save(f,dict(items=list(data.values())))
    return len(data)
if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('batch');p.add_argument('manifest',type=Path)
    args=p.parse_args()
    print(register(args.batch,json.loads(args.manifest.read_text())['items']),'registered')
