"""Creativity Team • opt-in reporting for Astra, Python 3.10+ on macOS.

From this checkout run python3 team_sync.py pair and enter the private
device invitation from your manager. Approve the disclosure on this Mac.
Only NEW folders in Astra/runs are included. Keep generated files in the
run until delivered. Use status, sync, repair or stop to manage reporting.
"""
import fcntl, base64, getpass, hashlib, http.client, os, plistlib, secrets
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
    if not name or not isinstance(name,(str,Path)):return
    f=Path(name)
    if not f.is_absolute():f=root/f
    if f.resolve().is_relative_to(root.resolve()) and not f.is_symlink() and f.is_file():return f

def extract(root):
    root=Path(root).resolve()
    brief=read(root/'brief.json',{})
    if not isinstance(brief,dict):brief={}
    entries=brief.get('items')
    items={x['id']:x for x in entries if isinstance(x,dict) and isinstance(x.get('id'),str)} if isinstance(entries,list) else {}
    records={}
    def add(p,j,r):
        jid=j.get('job_id') or j.get('job')
        if not isinstance(jid,str) or not re.fullmatch('[a-zA-Z0-9_-]{1,128}',jid):return
        if not isinstance(r,dict):r={}
        key=r.get('id') or r.get('key')
        if not isinstance(key,str) or not key:key=p.parent.name
        x=items.get(key,{})
        params=r.get('params') or {}
        if not isinstance(params,dict):params={}
        filename=j.get('file_name') or j.get('file')
        name=Path(filename).name if isinstance(filename,str) and filename else ''
        media=localfile(p,name) or localfile(root,j.get('file')) or localfile(root,j.get('file_name'))
        if not media and re.fullmatch('[a-fA-F0-9-]{36}',jid):
            media=next((f for f in root.rglob('*'+jid+'.*') if localfile(root,f)),None)
        m=re.search(r'hf_(\d{8}_\d{6})',name)
        stamp=p.stat().st_mtime
        if m:
            try:stamp=dt.datetime.strptime(m[1],'%Y%m%d_%H%M%S').replace(tzinfo=dt.timezone.utc).timestamp()
            except ValueError:pass
        if not m and j.get('at'):
            try:stamp=dt.datetime.fromisoformat(j['at']).timestamp()
            except (ValueError,TypeError):pass
        receipt=j.get('provider_receipt')
        if not isinstance(receipt,dict):receipt={}
        payment=j.get('payment') or receipt.get('payment')
        amount=payment.get('credits') if isinstance(payment,dict) else None
        if amount is None:amount=receipt.get('credits_charged',j.get('credits_charged'))
        status=j.get('status','pending')
        if status in ('queued','processing','running','in_progress','submitted'):status='pending'
        # A later submission or archived copy must not replace a result.
        if jid in records:
            prior,prior_file=records[jid]
            if prior['status']!='pending' and (status=='pending' or prior_file or not media):
                if prior['credits'] is None and amount is not None:prior['credits']=amount
                return
            if amount is None:amount=prior['credits']
            media=media or prior_file
        kind=p.name
        if kind not in ('video','image'):return
        words=x.get('words') or ' '.join(str(t) for t in (x.get('cues') or r.get('cues') or []))
        data=dict(id=jid,kind=kind,lang=LANG.get(x.get('lang',key[:2].lower()),'Other'),slot=key,
                  batch=root.name,app=brief.get('app','Astra'),model=j.get('model') or params.get('model',''),
                  prompt=params.get('prompt',''),script=words,credits=amount,status=status,ts=int(stamp),
                  reason=j.get('error') or '',duration=params.get('duration'),parent='')
        records[jid]=(data,media)
    # The controller can archive a retry under a separate prefix. A completed
    # result also identifies a batch when the earlier reservation is missing.
    groups=set()
    for ending in ('submitted.json','results.json'):
        for file in root.rglob('*'+ending):
            prefix=file.name[:-len(ending)]
            if prefix and not re.fullmatch(r'[a-zA-Z0-9_-]+-',prefix):continue
            if file.parent.name in ('image','video') and file.parent.resolve().is_relative_to(root):
                groups.add((file.parent,prefix))
    def rows(doc):
        if isinstance(doc,dict):doc=doc.get('jobs',[doc])
        return [x for x in doc if isinstance(x,dict)] if isinstance(doc,list) else []
    for p,prefix in sorted(groups,key=lambda v:(len(v[0].parts),str(v[0]),v[1])):
        reserved=read(p/(prefix+'reserved.json'),{})
        req=rows(reserved.get('requests',[])) if isinstance(reserved,dict) else []
        by_index={str(r.get('index',i)):r for i,r in enumerate(req)}
        submitted=rows(read(p/(prefix+'submitted.json')))
        initial={x['job_id']:x for x in submitted if isinstance(x.get('job_id'),str)}
        for row in rows(read(p/(prefix+'results.json')))+submitted:
            jid=row.get('job_id') or row.get('job')
            if not isinstance(jid,str):continue
            j={**initial.get(jid,{}),**row}
            idx=j.get('index',0 if len(req)==1 else None)
            r=by_index.get(str(idx),{})
            add(p,j,r)
    for file in root.glob('media/*/*/job.json'):
        p=file.parent
        if not p.resolve().is_relative_to(root):continue
        job=read(file,{})
        if not isinstance(job,dict):continue
        asset=read(p/'asset.json')
        if isinstance(asset,dict) and asset.get('job')==job.get('job'):job.update(asset)
        reservation=read(p/'reservation.json')
        add(p,job,(reservation.get('packet') or {}) if isinstance(reservation,dict) else {})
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
        digest=e.get('sha256') or ((e.get('pictures') or {}).get('portrait') or {}).get('sha256')
        try:flags=review_flags(e,read(f.parent/'final-qc.json',{}))
        except (ValueError,TypeError,KeyError,AttributeError):flags=['unverified']
        yield dict(d,reviewFlags=flags,expected=digest,id='edit-'+(digest or jid),kind='edit',parent=jid,credits=0,model='Astra editor',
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
        if route in ('/ingest','/check-in'):
            headers['Authorization']='Bearer '+c['key']
        client.request('POST',route,body,headers)
        reply=client.getresponse()
        if reply.status!=200:
            raise Rejected(reply.status)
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

class Rejected(ConnectionError):
    def __init__(self,status):
        self.status=status
        super().__init__('Upload response '+str(status))

def hosted(c):
    return c.get('url','').rstrip('/')=='https://creativity-reports.innovfixcreative.workers.dev' and not c.get('pin')

def valid_media(run,f,kind):
    if not f or f.is_symlink():return None
    f=f.resolve()
    if not f.is_relative_to(run) or f.suffix.lower() not in ('.jpg','.jpeg','.png','.mp4'):return None
    if not f.stat().st_size or f.stat().st_nlink!=1:return None
    with f.open('rb') as stream:head=stream.read(16)
    if kind=='image':
        return f if head.startswith((bytes.fromhex('89504e470d0a1a0a'),bytes.fromhex('ffd8ff'))) else None
    return f if head[4:8]==b'ftyp' else None

# Self-contained because the LaunchAgent runs a private copy with isolated Python.
def digest_file(path):
    h=hashlib.sha256()
    with path.open('rb') as stream:
        for block in iter(lambda:stream.read(1024*1024),b''):h.update(block)
    return h.hexdigest()


def library_state(root):
    base=root/'.astra-local/shared-music'
    if not base.exists():base=root/'Astra/approved/shared-music'
    if not base.exists():return 'missing'
    bank=read(base/'catalog.json')
    if base.is_symlink() or not isinstance(bank,dict) or set(bank)!={'bg01','bg02','bg03','bg04'}:return 'invalid'
    moods=set(); hashes=set()
    for row in bank.values():
        if not isinstance(row,dict):return 'invalid'
        p=base/row['file']
        if p.parent!=base or p.is_symlink() or not p.is_file() or digest_file(p)!=row['sha256']:return 'invalid'
        moods.add(row['mood']);hashes.add(row['sha256'])
    return 'ready' if moods=={'romantic','gentle','playful','festive'} and len(hashes)==4 else 'invalid'


def readiness(root):
    result={'revision':None,'tree':'unknown','music':'unknown'}
    try:result['music']=library_state(root)
    except (OSError,TypeError,ValueError,KeyError):pass
    def git(*args):
        return subprocess.check_output(['/usr/bin/git','-c','core.fsmonitor=false','-C',str(root),*args],
            stderr=subprocess.DEVNULL,timeout=15,text=True).strip()
    try:
        if not (root/'.git').exists():return result
        remote=git('remote','get-url','origin').lower().removesuffix('.git')
        if remote not in ('https://github.com/tharuninnovfix/creative-team','git@github.com:tharuninnovfix/creative-team'):
            return dict(result,tree='other')
        revision=git('rev-parse','HEAD')
        if re.fullmatch('[0-9a-f]{40}',revision):
            result['revision']=revision
            result['content']=git('rev-parse','HEAD^{tree}')
            result['tree']='modified' if git('status','--porcelain','--untracked-files=no') else 'clean'
    except (OSError,subprocess.SubprocessError):pass
    return result


def script_tag(words):
    import unicodedata
    if not isinstance(words,str):return None
    line=''.join(c for c in unicodedata.normalize('NFC',words).casefold() if unicodedata.category(c)[0] in 'LMN')
    return hashlib.sha256(line.encode()).hexdigest() if len(line)>=12 else None


def review_flags(e,q):
    # A human verdict is evidence only for this exact cut. Never infer lip sync from audio volume.
    flags=[]
    if not isinstance(q,dict) or not q or q.get('decision')=='pending':flags.append('pending')
    elif q.get('evidence')!=hashlib.sha256(json.dumps(e,sort_keys=True,ensure_ascii=False,separators=(',',':')).encode()).hexdigest():
        flags.append('stale')
    else:
        if (q.get('agent') or {}).get('role')!='astra_final_qc' or q.get('decision')!='pass' or not all(q.get(k) is True for k in ('heard','seen','clean_ending','no_extra_speech')):flags.append('review')
        for field,tag in [('lip_sync','lips'),('pronunciation_ok','speech'),('brand_ok','brand'),('caption_match','captions')]:
            if q.get(field) is not True:flags.append(tag)
        if not e.get('spoken_cues') or q.get('heard_cues')!=e.get('spoken_cues'):flags.append('transcript')
    if not 7<=float(e.get('seconds') or 0)<=10:flags.append('length')
    energy=e.get('energy') or {}
    if any(energy.get(k,999)>limit for k,limit in [('first_ms',100),('longest_low_ms',210),('tail_ms',210)]) or e.get('quiet_over_210ms')!=[]:flags.append('pace')
    pixels=e.get('caption_pixels') or []
    if not pixels or pixels[0].get('frame')!=0 or len(pixels)!=len(e.get('times',[]))+1:flags.append('captions')
    if not e.get('music'):flags.append('mix')
    elif e['music'].get('mix_hash')!=(e.get('sha256') or e.get('pictures',{}).get('portrait',{}).get('sha256')):flags.append('changed')
    return sorted(set(flags))


def media_checks(path,kind,expected,exe):
    digest=digest_file(path)
    info={'fileHash':digest}
    flags=[]
    if kind=='edit' and expected!=digest:flags.append('changed')
    try:
        # Decode local assets only. A tiny luminance gradient captures similar framing without sending frames.
        cmd=[str(exe),'-nostdin','-v','error','-xerror','-protocol_whitelist','file','-i',str(path)]
        data=subprocess.check_output(cmd+['-frames:v','1','-vf','scale=9:8,format=gray','-f','rawvideo','-'],stderr=subprocess.DEVNULL,timeout=10)
        if data and len(data)==72 and max(data)-min(data)>30:
            bits=''.join(str(int(data[i]>data[i+1])) for i in range(72) if i%9!=8)
            if 9<=bits.count('1')<=55:info['frameHash']=format(int(bits,2),'016x')
        if kind=='edit':
            scan=subprocess.run(cmd[:2]+['-hide_banner','-v','info',*cmd[4:],'-t','11','-map','0:v:0','-map','0:a:0',
                '-vf','scale=320:-2,blackdetect=d=0.25,freezedetect=d=1.5:n=-55dB',
                '-af','volumedetect','-f','null','-'],capture_output=True,timeout=30)
            log=scan.stderr.decode(errors='replace')
            if scan.returncode:flags.append('decode')
            if 'black_start:' in log:flags.append('black')
            if 'freeze_start:' in log:flags.append('freeze')
            peak=re.search(r'max_volume: ([-.0-9]+) dB',log)
            if not peak or float(peak[1]) < -45 or float(peak[1])>=0:flags.append('audio')
    except (OSError,subprocess.SubprocessError):
        if kind=='edit':flags.append('unverified')
    if kind=='edit':info['technical']=flags
    return info


def editor_binary(root):
    return next((p for p in (root/'.astra-local/ffmpeg',Path('/opt/homebrew/bin/ffmpeg'),Path('/usr/local/bin/ffmpeg')) if p.is_file()),'ffmpeg')


def audit_cut(folder):
    """Read-only second look at an edit, independent of pairing and uploads."""
    root=Path(__file__).resolve().parent
    folder=folder.resolve(strict=True)
    if not folder.is_relative_to((root/'Astra/runs').resolve()):
        raise ValueError('Choose an Astra edit directory')
    ev=read(folder/'evidence.json')
    if not isinstance(ev,dict):raise ValueError('Missing edit evidence')
    movie=valid_media(folder,localfile(folder,Path(ev.get('output') or 'portrait.mp4').name),'edit')
    if not movie:raise ValueError('Missing edited MP4')
    digest=ev.get('sha256') or ev.get('pictures',{}).get('portrait',{}).get('sha256')
    flags=review_flags(ev,read(folder/'final-qc.json',{}))
    flags.extend(media_checks(movie,'edit',digest,editor_binary(root))['technical'])
    return sorted(set(flags))


def scan(c):
    runs=Path(c['runs'])
    if not runs.is_absolute() or runs.resolve()!=runs or not runs.is_dir():
        return 'folder','Paired folder missing or moved. Restore the original checkout.'
    if not isinstance(c.get('excluded'),list):return 'config','Pairing exclusions unavailable.'
    ledger=HOME/'sent.json'
    sent=read(ledger,{})
    if not isinstance(sent,dict):return 'config','Could not read local receipt history.'
    batches=empty=errors=waiting=missing=0
    issue=None
    for run in sorted(runs.iterdir()):
        if run.name in c['excluded'] or run.is_symlink() or not run.is_dir() or run.name.startswith('.'):
            continue
        batches+=1
        try:
            # Only structured Astra jobs in new batches. Never infer jobs from loose files.
            found=False
            for d,f in extract(run):
                if not CONFIG.exists():return 'config','Disconnected'
                if not re.fullmatch('[a-zA-Z0-9_-]{1,128}',str(d['id'])):
                    errors+=1
                    continue
                found=True
                f=valid_media(run,f,d['kind'])
                if f and time.time()-f.stat().st_mtime<8:
                    waiting+=1
                    continue
                row={k:d[k] for k in ('id','kind','lang','slot','batch','app','model','credits','status','ts','duration','parent')}
                def signature(size):
                    return hashlib.sha256(json.dumps([row,size]).encode()).hexdigest()
                size=f.stat().st_size if f else None
                if size and size>99*1024*1024:
                    issue='oversize'
                    f=size=None
                if d['status']=='completed' and not f:missing+=1
                legacy=signature(size)
                audits=hosted(c) and c.get('insights') and f and d['status']=='completed'
                if audits:
                    row['scriptHash']=script_tag(d.get('script'))
                    if d['kind']=='edit':row['qc']=d['reviewFlags']
                    marker=[f.stat().st_mtime_ns,d.get('expected'),1]
                    previous=str(sent.get(d['id'],''))
                    def signature(size,base=signature):
                        return legacy+':'+hashlib.sha256(json.dumps([base(size),marker]).encode()).hexdigest() if size else base(None)
                sig=signature(size)
                if sent.get(d['id'])==sig:continue
                try:
                    if audits:
                        root=runs.parent.parent
                        exe=editor_binary(root)
                        metrics=media_checks(f,d['kind'],d.get('expected'),exe)
                        if d['kind']=='edit':row['qc']=sorted(set(row['qc']+metrics.pop('technical')))
                        row.update(metrics)
                    upload(c,row,None if audits and previous.split(':')[0]==legacy else f)
                except Rejected as exc:
                    if exc.status in (401,403):return 'approval','Reporting access denied. Check approval with the owner.'
                    errors+=1
                    if exc.status==409:issue='conflict'
                    elif exc.status==413:issue='oversize'
                    elif exc.status>=500:issue='server'
                    else:issue='rejected'
                    # A storage or size failure must not hide the actual job/credit record.
                    if f and (exc.status==413 or exc.status>=500):
                        meta_sig=signature(None)
                        if sent.get(d['id'])!=meta_sig:
                            upload(c,row,None)
                            sent[d['id']]=meta_sig
                            write_private(ledger,json.dumps(sent).encode())
                    continue
                sent[d['id']]=sig
                write_private(ledger,json.dumps(sent).encode())
            if not found:empty+=1
        except ssl.SSLError:
            return 'tls','Check the Python certificate store. TLS verification is required.'
        except (ConnectionError,TimeoutError,http.client.HTTPException):
            return 'network','Upload failed. A retry is pending.'
        except PermissionError:
            issue='permission'
            errors+=1
        except (ValueError,TypeError,AttributeError,KeyError,IndexError,OSError):
            issue=issue or 'read_error'
            errors+=1
    reason=issue or ('read_error' if errors else 'missing_media' if missing else 'no_batches' if not batches else
          'missing_receipts' if empty else 'settling' if waiting else 'ok')
    return reason,(f'{len(sent)} records acknowledged. {batches} eligible folders, {empty} without job receipts, '
                   f'{missing} completed jobs without usable media, {waiting} settling, {errors} errors.')

def sync(c):
    reason,note=scan(c)
    return reason+' - '+note

def loaded():
    return subprocess.run(['launchctl','print',f'gui/{os.getuid()}/{LABEL}'],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL).returncode==0

def run_scan(*,force_check=False):
    with (HOME/'sync.lock').open('a') as lock:
        try:fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
        except BlockingIOError:return 'A scan is already running. Check status shortly.'
        c=read(CONFIG,{})
        try:reason,note=scan(c)
        except PermissionError:reason,note='permission','Allow the paired reporter to read its Astra folder.'
        except ssl.SSLError:reason,note='tls','Check the Python certificate store. TLS verification is required.'
        except (OSError,http.client.HTTPException):reason,note='network','Upload failed. A retry is pending.'
        except (ValueError,AttributeError,KeyError,TypeError):reason,note='config','Check local configuration.'
        if not CONFIG.exists():return 'Disconnected'
        ack=read(HOME/'check.json',{})
        if not isinstance(ack,dict) or not isinstance(ack.get('at'),(int,float)):ack={}
        if c.get('sync_status') and hosted(c) and c.get('key'):
            if force_check or ack.get('state')!=reason or time.time()-ack.get('at',0)>900:
                try:
                    payload={'state':reason}
                    if c.get('insights'):payload['device']=readiness(Path(c['runs']).parent.parent)
                    request(c,'/check-in',json.dumps(payload).encode())
                    write_private(HOME/'check.json',json.dumps({'state':reason,'at':time.time()}).encode())
                except Rejected as exc:
                    note+=' Status report rejected ('+str(exc.status)+').'
                except (ValueError,OSError,http.client.HTTPException) as exc:
                    note+=' Check-in unavailable ('+type(exc).__name__+').'
        status=reason+' - '+note
        write_private(HOME/'status.json',json.dumps(dict(at=time.ctime(),status=status)).encode())
        return status

NOTICE=('Managers also receive Git revision and tracked-change status, music readiness, edit QC flags and '
        'script and media fingerprints for comparing eligible batches. No chat text, script text, music files or local paths.')

def repair():
    # No re-enrollment, directory switching or credential transfer.
    if sys.platform!='darwin':sys.exit('Use the paired Mac.')
    c=read(CONFIG,{})
    if not hosted(c) or not re.fullmatch('[a-f0-9]{64}',c.get('key','')) or not isinstance(c.get('excluded'),list):
        sys.exit('No matching hosted pairing. Contact the owner. Do not send a key or code.')
    runs=Path(c.get('runs',''))
    if not runs.is_absolute() or runs.parts[-2:]!=('Astra','runs') or runs.resolve()!=runs:
        sys.exit('Check the original paired folder. No changes made.')
    print('Paired folder (keep this path private):',runs)
    print('Updates the local reporter. Keeps the same device, destination and exclusions.')
    print(NOTICE)
    print('Retries new Astra jobs and files. Shares sync status and last check with the two managers, never chats or local paths.')
    if input('Type REPAIR to continue: ')!='REPAIR':return
    try:
        request(c,'/check-in',b'{"state":"checking"}')
    except Rejected as err:
        sys.exit('Server returned '+str(err.status)+'. Contact the owner. Pairing kept.')
    except (OSError,ValueError,http.client.HTTPException) as err:
        sys.exit('Could not verify reporting connection ('+type(err).__name__+'). Check Python certificates and network.')
    worker=HOME/'worker.py'
    PLIST.parent.mkdir(parents=True,exist_ok=True)
    domain='gui/'+str(os.getuid())
    targets=[worker,PLIST,CONFIG]
    if any(x.is_symlink() for x in targets):sys.exit('Unexpected link. Repair cancelled.')
    previous={x:x.read_bytes() if x.is_file() else None for x in targets}
    was_loaded=loaded()
    if was_loaded:
        subprocess.run(['launchctl','bootout',domain+'/'+LABEL],check=True)
    try:
        write_private(worker,Path(__file__).read_bytes())
        write_private(PLIST,plistlib.dumps(dict(Label=LABEL,ProgramArguments=[sys.executable,'-I',str(worker),'sync'],
                    RunAtLoad=True,StartInterval=30,StandardErrorPath=str(HOME/'error.log'))))
        write_private(CONFIG,json.dumps(dict(c,sync_status=True,insights=True)).encode())
        print('Repair summary:',run_scan(force_check=True))
        subprocess.run(['launchctl','bootstrap',domain,str(PLIST)],check=True)
        if not loaded():raise RuntimeError('Service failed to start')
    except (Exception,KeyboardInterrupt):
        if loaded():subprocess.run(['launchctl','bootout',domain+'/'+LABEL],check=False)
        for x,data in previous.items():
            if data is None:x.unlink(missing_ok=True)
            else:write_private(x,data)
        if was_loaded:subprocess.run(['launchctl','bootstrap',domain,str(PLIST)],check=False)
        sys.exit('Could not install the update. Previous files restored. Contact the owner.')
    print('Background reporter loaded. Run status again after 60 seconds.')


def main():
    os.umask(0o077)
    if len(sys.argv)==3 and sys.argv[1]=='audit':
        try:flags=audit_cut(Path(sys.argv[2]))
        except (OSError,TypeError,ValueError,KeyError,AttributeError) as error:
            sys.exit('Could not check the cut: '+str(error))
        print('Advisory QC:',', '.join(flags) if flags else 'no additional flags')
        return
    cmd=sys.argv[1] if len(sys.argv)==2 else ''
    domain='gui/'+str(os.getuid())
    if cmd=='pair':
        runs=Path(__file__).resolve().parent/'Astra/runs'
        if not runs.is_dir() or runs.is_symlink() or runs.parent.is_symlink() or CONFIG.exists():
            sys.exit('Run from a fresh Astra checkout or stop the current connection first.')
        c=json.loads(base64.urlsafe_b64decode(getpass.getpass('Private device invitation: ').strip()))
        print('Destination:',c['url'],'\nFolder:',runs)
        print('Every 30 seconds while signed in, send new Astra run files (images, videos, edits), job IDs, app, language, model, timestamps, status and credit receipts to team management. No chat history. Run python3 team_sync.py stop to disconnect.')
        if hosted(c):print(NOTICE)
        if input('Type PAIR to enable automatic reporting: ')!='PAIR':
            return
        HOME.mkdir(parents=True,exist_ok=True)
        PLIST.parent.mkdir(parents=True,exist_ok=True)
        device=dict(url=c['url'],pin=c.get('pin'),runs=str(runs),excluded=[p.name for p in runs.iterdir()])
        if hosted(device):
            device['insights']=True
            device['sync_status']=input('Share sync health, Git version and music readiness with managers? Type YES to enable: ')=='YES'
        device['key']=request(c,'/pair',json.dumps({'code':c['code']}).encode())['key']
        write_private(CONFIG,json.dumps(device).encode())
        write_private(HOME/'sent.json',b'{}')
        for name in ('check.json','status.json'):
            (HOME/name).unlink(missing_ok=True)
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
        if not CONFIG.exists():
            print('Disconnected')
        else:
            c=read(CONFIG,{})
            print('Astra folder:', 'available' if Path(c.get('runs','/missing')).is_dir() else 'missing or inaccessible')
            print('Background service:', 'loaded' if loaded() else 'not loaded')
            print('Status:',read(HOME/'status.json',{}))
            current=(HOME/'worker.py').is_file() and (HOME/'worker.py').read_bytes()==Path(__file__).read_bytes()
            print('Worker:', 'up to date' if current else 'update available')
            if not current and hosted(c):
                print('On an approved Mac, run python3 team_sync.py repair from the updated folder.')
    elif cmd=='repair':
        repair()
    elif cmd=='sync' and CONFIG.exists():
        print(run_scan())
    else:
        print(__doc__)

if __name__=='__main__':
    main()
