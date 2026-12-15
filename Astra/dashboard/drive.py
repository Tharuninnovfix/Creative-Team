"""Transfer only complete, approved triples. The connector can also drain the queue."""
import json,os,hashlib,uuid,re,urllib.request,urllib.parse
from ratio import digest,save
BASE='https://www.googleapis.com/drive/v3/files'
def request(url,payload=None,ctype=None):
    token=os.environ.get('ASTRA_DRIVE_ACCESS_TOKEN')
    if not token:raise ValueError('No local Drive connection')
    r=urllib.request.Request(url,data=payload,headers={'Authorization':'Bearer '+token,'Content-Type':ctype or 'application/json'})
    with urllib.request.urlopen(r,timeout=150) as res:return json.load(res)
def folder(url):
    m=re.fullmatch(r'https://drive\.google\.com/drive/(?:u/\d+/)?folders/([\w-]+)(?:\?[^\s]*)?',url)
    if not m:raise ValueError('Missing approved Drive folder')
    return m[1]
def transfer(base,job):
    if not os.environ.get('ASTRA_DRIVE_ACCESS_TOKEN'):return False
    approved=job['approval']
    if approved.get('action')!='approve_and_submit' or not approved['qc_clear']:raise ValueError('No approval')
    check=json.loads((base/'verified.json').read_text())
    if check['approval']!=approved or check['files']!=job['verified'] or len(check['files'])!=3:raise ValueError('Receipt mismatch')
    target=folder(job['destination'])
    info=request(BASE+'/'+target+'?supportsAllDrives=true&fields=id,mimeType,trashed,capabilities(canAddChildren)')
    if info.get('trashed') or info['mimeType']!='application/vnd.google-apps.folder' or not info['capabilities'].get('canAddChildren'):raise ValueError('Invalid or read-only delivery folder')
    files=[]
    for row in job['verified']:
        f=base/row['file']
        if not f.resolve().is_relative_to(base.resolve()) or digest(f)!=row['sha256']:raise ValueError('Export changed')
        files.append((f,hashlib.md5(f.read_bytes()).hexdigest()))
    def find(parent,name):
        if not re.fullmatch(r'[A-Za-z0-9_.-]+',name):raise ValueError('Unsafe delivery name')
        rs=request(BASE+'?'+urllib.parse.urlencode(dict(q=f"'{parent}' in parents and name='{name}' and trashed=false",fields='files(id,mimeType,name,md5Checksum,webViewLink)',supportsAllDrives='true',includeItemsFromAllDrives='true')))['files']
        if len(rs)>1:raise ValueError('Duplicate Drive names. Check destination.')
        return rs[0] if rs else None
    def subfolder(parent,name):
        sub=find(parent,name)
        if not sub:
            sub=request(BASE+'?supportsAllDrives=true&fields=id,mimeType',json.dumps(dict(parents=[parent],name=name,mimeType='application/vnd.google-apps.folder')).encode())
        if sub['mimeType']!='application/vnd.google-apps.folder':raise ValueError('Folder conflict')
        return sub['id']
    if job.get('language'):
        target=subfolder(target,job['language'])
    results=[]
    for f,md5 in files:
        parent=subfolder(target,f.parent.name)
        found=find(parent,f.name)
        if not found:
            sep='astra'+uuid.uuid4().hex
            meta=json.dumps(dict(name=f.name,parents=[parent],mimeType='video/mp4'))
            body=(f'--{sep}\r\nContent-Type: application/json; charset=UTF-8\r\n\r\n{meta}\r\n--{sep}\r\nContent-Type: video/mp4\r\n\r\n').encode()+f.read_bytes()+f'\r\n--{sep}--\r\n'.encode()
            found=request('https://www.googleapis.com/upload/drive/v3/files?uploadType=multipart&supportsAllDrives=true&fields=id',body,'multipart/related; boundary='+sep)
        result=request(BASE+'/'+found['id']+'?supportsAllDrives=true&fields=id,parents,name,md5Checksum,webViewLink')
        if result.get('md5Checksum')!=md5 or parent not in result.get('parents',[]) or result['name']!=f.name:raise ValueError('Drive file conflict. Existing file preserved.')
        results.append(result);save(base/'drive-receipts.json',results)
    save(base/'drive-queue.json',dict(job,status='verified',results=results))
    return True
