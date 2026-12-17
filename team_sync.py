"""Creativity Team • opt-in reporting for Astra, Python 3.10+ on macOS.

From this checkout run python3 team_sync.py pair and enter the private
device invitation from your manager. Approve the disclosure on this Mac.
Only NEW folders in Astra/runs are included. Keep generated files in the
run until delivered. Use status, sync or stop to manage reporting.
"""
import base64, getpass, hashlib, http.client, os, plistlib, secrets
import ssl, subprocess, sys, time, urllib.parse
import datetime as dt, json,re
from pathlib import Path
LANG={'te':'Telugu','ta':'Tamil','kn':'Kannada','ml':'Malayalam','hi':'Hindi'}
def read(p,default=None):
    try:
        if p.is_symlink() or p.stat().st_size>20_000_000:return default
        return json.loads(p.read_text())
    except (OSError,ValueError):return default

def localfile(root,name):
    if not name:return
    f=Path(name)
    if not f.is_absolute():f=root/f
    if f.is_file() and not f.is_symlink() and f.resolve().is_relative_to(root.resolve()):return f

def extract(root):
    root=Path(root).resolve()
    brief=read(root/'brief.json',{})
    items={x['id']:x for x in brief.get('items',[]) if 'id' in x}
    records={}
    def add(p,j,r):
        jid=j.get('job_id') or j.get('job')
        if not jid:return
        key=r.get('id') or r.get('key') or p.parent.name
        x=items.get(key,{})
        params=r.get('params',{})
        name=Path(j.get('file_name') or j.get('file') or 'unknown').name
        media=localfile(p,name) or localfile(root,j.get('file'))
        if not media and re.fullmatch('[a-fA-F0-9-]{36}',jid):
            media=next((f for f in root.rglob('*'+jid+'.*') if localfile(root,f)),None)
        if jid in records and records[jid][0]['status']!='pending' and (records[jid][1] or not media):return
        m=re.search(r'hf_(\d{8}_\d{6})',name)
        stamp=dt.datetime.strptime(m[1],'%Y%m%d_%H%M%S').replace(tzinfo=dt.timezone.utc).timestamp() if m else p.stat().st_mtime
        if not m and j.get('at'):
            try:stamp=dt.datetime.fromisoformat(j['at']).timestamp()
            except ValueError:pass
        receipt=j.get('provider_receipt')
        if not isinstance(receipt,dict):receipt={}
        amount=(j.get('payment') or receipt.get('payment') or {}).get('credits')
        if amount is None:amount=receipt.get('credits_charged',j.get('credits_charged'))
        status=j.get('status','pending')
        if status in ('queued','processing','running','in_progress','submitted'):status='pending'
        kind=p.name
        if kind not in ('video','image'):return
        words=x.get('words') or ' '.join(x.get('cues',[]) or r.get('cues',[]))
        data=dict(id=jid,kind=kind,lang=LANG.get(x.get('lang',key[:2].lower()),'Other'),slot=key,
                  batch=root.name,app=brief.get('app','Astra'),model=j.get('model') or params.get('model',''),
                  prompt=params.get('prompt',''),script=words,credits=amount,status=status,ts=int(stamp),
                  reason=j.get('error') or '',duration=params.get('duration'),parent='')
        records[jid]=(data,media)
    for file in sorted(root.rglob('submitted.json'),key=lambda f:len(f.parts)):
        p=file.parent
        if p.name not in ('image','video'):continue
        if not p.resolve().is_relative_to(root):continue
        req=read(p/'reserved.json',{}).get('requests',[])
        submitted=read(file,[])
        for j in read(p/'results.json',None) or submitted:
            initial=next((x for x in submitted if x.get('job_id')==j.get('job_id')), {})
            j={**initial,**j}
            idx=j.get('index',0)
            if 0<=idx<len(req):add(p,j,req[idx])
    for file in root.glob('media/*/*/job.json'):
        p=file.parent
        if not p.resolve().is_relative_to(root):continue
        add(p,read(p/'asset.json') or read(file,{}),read(p/'reservation.json',{}).get('packet',{}))
    yield from records.values()
    for f in root.rglob('evidence.json'):
        if not f.resolve().is_relative_to(root):continue
        e=read(f,{})
        if not isinstance(e,dict):continue
        jid=e.get('job') or (e.get('input') or {}).get('job')
        if jid not in records:continue
        media=localfile(f.parent,Path(e.get('output') or 'portrait.mp4').name)
        if not media or media.suffix.lower()!='.mp4':continue
        d=records[jid][0]
        yield dict(d,id='edit-'+e.get('sha256',jid),kind='edit',parent=jid,credits=0,model='Astra editor',
                   ts=int(media.stat().st_mtime),duration=e.get('seconds'),status='completed'),media

HOME = Path.home() / 'Library/Application Support/Creativity Team Reporter'
CONFIG = HOME / 'device.json'
LABEL = 'in.innovfix.creativity.reporter'
PLIST = Path.home() / 'Library/LaunchAgents' / (LABEL+'.plist')

def write_private(path, data):
    temp = path.with_name(secrets.token_hex(16))
    with temp.open('xb') as f:
        f.write(data)
    temp.replace(path)

def request(c, route, body, content='application/json'):
    url = urllib.parse.urlsplit(c['url'])
    if url.scheme != 'https' or not url.hostname or url.username or url.path not in ('','/'):
        raise ValueError('Expected an HTTPS reporting origin')
    ctx = ssl.create_default_context()
    if c.get('pin'):
        # An office certificate is authenticated by its invitation fingerprint.
        ctx.check_hostname = False
        ctx.verify_mode = ssl.CERT_NONE
    client = http.client.HTTPSConnection(url.hostname, url.port, context=ctx, timeout=60)
    try:
        client.connect()
        if c.get('pin') and not secrets.compare_digest(c['pin'],hashlib.sha256(client.sock.getpeercert(True)).hexdigest()):
            raise ValueError('Reporting certificate changed. Ask the owner to re-pair.')
        headers={'Content-Type':content}
        if route=='/ingest':
            headers['Authorization']='Bearer '+c['key']
        client.request('POST',route,body,headers)
        reply=client.getresponse()
        if reply.status!=200:
            raise ConnectionError('Check approval or pause status' if reply.status==403 else 'Upload response '+str(reply.status))
        return json.loads(reply.read(4096))
    finally:
        client.close()

def upload(c, data, media):
    boundary=secrets.token_hex(24)
    def part(name):
        return ('--'+boundary+'\r\nContent-Disposition: form-data; name="'+name+'"').encode()
    body=part('record')+b'\r\n\r\n'+json.dumps(data).encode()+b'\r\n'
    if media:
        body+=part('media')+b'; filename="asset"\r\nContent-Type: application/octet-stream\r\n\r\n'+media.read_bytes()+b'\r\n'
    return request(c,'/ingest',body+b'--'+boundary.encode()+b'--\r\n','multipart/form-data; boundary='+boundary)

def sync(c):
    runs=Path(c['runs'])
    if runs.resolve()!=runs:raise ValueError('Project path changed')
    ledger=HOME/'sent.json'
    sent=read(ledger,{})
    errors=0
    for run in runs.iterdir():
        if run.name in c['excluded'] or run.is_symlink() or not run.is_dir() or not (run/'brief.json').is_file():
            continue
        try:
            for d,f in extract(run):
                if not CONFIG.exists():return 'Disconnected'
                if not re.fullmatch('[a-zA-Z0-9_-]{1,128}',str(d['id'])):
                    continue
                if f:
                    f=f.resolve()
                    if not f.is_relative_to(run.resolve()) or f.suffix.lower() not in ('.jpg','.jpeg','.png','.mp4'):
                        f=None
                if f and (f.stat().st_size==0 or f.stat().st_nlink>1):f=None
                if f:
                    with f.open('rb') as stream:head=stream.read(16)
                    if not (head.startswith((b'\x89PNG\r\n\x1a\n',b'\xff\xd8\xff')) if d['kind']=='image' else head[4:8]==b'ftyp'):
                        f=None
                if f and time.time()-f.stat().st_mtime<8:
                    continue
                row={k:d[k] for k in ('id','kind','lang','slot','batch','app','model','credits','status','ts','duration','parent')}
                sig=hashlib.sha256(json.dumps([row,f.stat().st_size if f else None]).encode()).hexdigest()
                if sent.get(d['id'])==sig:
                    continue
                if f and f.stat().st_size>99*1024*1024:
                    upload(c,row,None)
                    errors+=1
                    continue
                try:
                    upload(c,row,f)
                except ConnectionError as exc:
                    if 'response 4' not in str(exc):raise
                    errors+=1
                    continue
                sent[d['id']]=sig
                write_private(ledger,json.dumps(sent).encode())
        except (ValueError,TypeError,AttributeError,KeyError,IndexError):
            errors+=1
    return str(len(sent))+' records acknowledged. '+str(errors)+' runs or files need attention.'

def main():
    os.umask(0o077)
    cmd=sys.argv[1] if len(sys.argv)==2 else ''
    domain='gui/'+str(os.getuid())
    if cmd=='pair':
        runs=Path(__file__).resolve().parent/'Astra/runs'
        if not runs.is_dir() or runs.is_symlink() or runs.parent.is_symlink() or CONFIG.exists():
            sys.exit('Run from a fresh Astra checkout or stop the current connection first.')
        c=json.loads(base64.urlsafe_b64decode(getpass.getpass('Private device invitation: ').strip()))
        print('Destination:',c['url'],'\nFolder:',runs)
        print('Every 30 seconds while signed in, send new Astra run files (images, videos, edits), job IDs, app, language, model, timestamps, status and credit receipts to team management. No chat history. Run python3 team_sync.py stop to disconnect.')
        if input('Type PAIR to enable automatic reporting: ')!='PAIR':
            return
        HOME.mkdir(parents=True,exist_ok=True)
        PLIST.parent.mkdir(parents=True,exist_ok=True)
        device=dict(url=c['url'],pin=c.get('pin'),runs=str(runs),excluded=[p.name for p in runs.iterdir()])
        device['key']=request(c,'/pair',json.dumps({'code':c['code']}).encode())['key']
        write_private(CONFIG,json.dumps(device).encode())
        write_private(HOME/'sent.json',b'{}')
        worker=HOME/'worker.py'
        write_private(worker,Path(__file__).read_bytes())
        write_private(PLIST,plistlib.dumps(dict(Label=LABEL,ProgramArguments=[sys.executable,'-I',str(worker),'sync'],RunAtLoad=True,StartInterval=30,StandardErrorPath=str(HOME/'error.log'))))
        subprocess.run(['launchctl','bootstrap',domain,str(PLIST)],check=True)
        print('Paired. Owner approval is required before uploads.')
    elif cmd=='stop':
        if PLIST.exists():
            subprocess.run(['launchctl','bootout',domain+'/'+LABEL],check=False)
            PLIST.unlink()
        CONFIG.unlink(missing_ok=True)
        print('Local reporting stopped. Ask the owner to revoke the device.')
    elif cmd=='status':
        print('Configured for '+read(CONFIG)['url'] if CONFIG.exists() else 'Disconnected')
        print(len(read(HOME/'sent.json',{})),'records acknowledged.',read(HOME/'status.json',{}))
    elif cmd=='sync' and CONFIG.exists():
        try:
            status=sync(read(CONFIG))
        except (OSError,ValueError,http.client.HTTPException) as exc:
            status='Retry pending. Check network, approval and folder access. '+type(exc).__name__
        write_private(HOME/'status.json',json.dumps(dict(at=time.ctime(),status=status)).encode())
        print(status)
    else:
        print(__doc__)

if __name__=='__main__':
    main()
