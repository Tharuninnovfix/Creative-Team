"""Local owner console. Opening it never starts generation or export."""
import json,os,re,secrets,sqlite3,sys,time,threading,traceback,webbrowser
from pathlib import Path
from http.server import BaseHTTPRequestHandler,ThreadingHTTPServer
from urllib.parse import urlparse
import ratio
HERE=Path(__file__).resolve().parent
RUNS=HERE.parent/'runs'
PORT=int(os.getenv('ASTRA_PORT','8764'))
HOST=f'127.0.0.1:{PORT}'
TOKEN=secrets.token_urlsafe(32)
BATCH=RUNS/(sys.argv[1] if __name__=='__main__' and len(sys.argv)>1 else 'five-09')
LOCK=threading.Lock()
STARTED=time.time()
def db():
    c=sqlite3.connect(BATCH/'review.sqlite',timeout=30)
    c.execute('CREATE TABLE IF NOT EXISTS decisions (id text, hash text, status text, data text, primary key(id,hash))')
    c.execute('CREATE TABLE IF NOT EXISTS log (id text, hash text, status text, at real, data text)')
    return c
def index():
    if BATCH.resolve().parent!=RUNS.resolve():raise ValueError('Unrecognized batch')
    doc=json.loads((BATCH/'review.json').read_text())
    records={x['id']:x for x in doc['items']}
    if len(records)!=len(doc['items']) or any(not re.fullmatch('[a-zA-Z0-9_-]+',k) for k in records):raise ValueError('Invalid batch IDs')
    return records
def safe(file):
    p=(BATCH/file).resolve()
    if not p.is_relative_to(BATCH.resolve()) or not p.is_file():raise ValueError('Missing file in this batch')
    return p
def state(c,x):
    r=c.execute('SELECT status,data FROM decisions WHERE id=? AND hash=?',(x['id'],x['hash'])).fetchone()
    return (r[0],json.loads(r[1])) if r else (x['gate'],{})
def change(c,x,s,data):
    args=(x['id'],x['hash'],s,json.dumps(data,ensure_ascii=False))
    c.execute('INSERT OR REPLACE INTO decisions VALUES (?,?,?,?)',args)
    c.execute('INSERT INTO log VALUES (?,?,?,?,?)',(*args[:3],time.time(),args[3]))
def listing():
    with db() as c:
        items=[]
        for x in index().values():
            s,data=state(c,x)
            items.append(dict(x,status=s,reason=data.get('reason',''),destination=data.get('destination',''),interrupted=s=='Exporting' and data.get('started',0)<STARTED))
        return dict(batch=BATCH.name,items=items,token=TOKEN)
def validate(x):
    if x['gate'] not in ('Ready','Native check'):raise ValueError('QC hold')
    src=safe(x['master'])
    if ratio.digest(src)!=x['hash']:raise ValueError('Edit changed. Review it again.')
    qdoc=json.loads(safe(x['report']).read_text())
    q=next((a for a in qdoc['reviews'] if a['id']==x['id']),None)
    if q is None:raise ValueError('Missing review')
    if qdoc['agent']['role']!='astra_final_qc' or q['version']!=x['version'] or q.get('mix_hash')!=x['hash'] or not all(q.get(k) for k in ['seen','heard','clean_ending','full_script_reviewed','lip_sync','brand_ok','two_framings','all_captions_visible','continuous_voice','no_extra_speech','immediate_hook']):raise ValueError('Independent playback checks incomplete')
    if x['seconds']<7 or x['gate'] not in ['Ready','Native check']:raise ValueError('QC hold')
    if q['decision']!='pass' and not (q['decision']=='hold' and x['gate']=='Native check' and q.get('pronunciation_ok') is None):raise ValueError('Review has unresolved defects')
    return src
def apply(req):
    records=index()
    chosen=req['items']
    if not chosen or len(chosen)>1000 or len({v['id'] for v in chosen})!=len(chosen):raise ValueError('Invalid selection')
    action=req['action']
    if action not in ('approve_and_submit','rework','resume'):raise ValueError('Unknown action')
    dest=req.get('destination','').strip()
    if dest and not re.fullmatch(r'https://drive\.google\.com/drive/(?:u/\d+/)?folders/[\w-]+(?:\?[^\s]*)?',dest):raise ValueError('Enter the actual Google Drive delivery folder link')
    todo=[]
    with db() as c:
        c.execute('BEGIN IMMEDIATE')
        for pick in chosen:
            x=records[pick['id']]
            if pick['hash']!=x['hash']:raise ValueError('This edit has changed')
            s,prior=state(c,x)
            if action=='resume':
                if s not in ('Export error','Exporting','Drive pending','Folder needed'):raise ValueError('No approved export to resume')
                if s=='Exporting' and prior.get('started',0)>=STARTED:raise ValueError('Already exporting')
                validate(x)
                data=prior.copy()
                if dest and data.get('destination') and data['destination']!=dest:raise ValueError('Destination already pinned')
                if dest:data['destination']=dest
            elif s not in ['Ready','Native check','Hold','Blocked']:raise ValueError('Already submitted')
            elif action=='rework':
                note=req.get('note','').strip()
                if not note:raise ValueError('Enter the requested correction')
                change(c,x,'Rework requested',dict(reason=note[:2000],at=time.time()))
                continue
            else:
                validate(x)
                if s=='Native check' and (len(chosen)!=1 or pick.get('native') is not True):raise ValueError('Confirm native listening separately')
                data=dict(action=action,hash=x['hash'],stem=x['stem'],id=x['id'],version=x['version'],at=time.time(),qc_clear=True,native_confirmed=pick.get('native') is True,destination=dest)
            data['started']=time.time()
            change(c,x,'Exporting',data)
            todo.append((x,data))
    return todo
def process(todo):
    with LOCK:
        for x,data in todo:
            with db() as c:
                status,current=state(c,x)
                if status!='Exporting' or current!=data:continue
            try:
                base=BATCH/'delivery'/x['id']/x['hash']
                approval={k:v for k,v in data.items() if k not in ('destination','reason','started')}
                output=ratio.export(validate(x),approval,base)
                route=data.get('destination')
                pending=dict(destination=route,approval=approval,verified=output['files'],status='pending',batch=BATCH.name)
                ratio.save(base/'drive-queue.json',pending)
                data.pop('reason',None)
                status='Drive pending' if route else 'Folder needed'
                if route:
                    import drive
                    if drive.transfer(base,pending):status='Delivered'
            except Exception as e:
                data['reason']=str(e)[:280]
                status='Export error'
            with db() as c:change(c,x,status,data)
class Handler(BaseHTTPRequestHandler):
    def send(self,n,t,b):
        self.send_response(n)
        for key,val in [('Content-Type',t),('Content-Length',str(len(b))),('Cache-Control','no-store'),('X-Frame-Options','DENY'),('X-Content-Type-Options','nosniff'),('Content-Security-Policy',"default-src 'self'; style-src 'self' 'unsafe-inline'; frame-ancestors 'none'; base-uri 'none'")]:self.send_header(key,val)
        self.end_headers();self.wfile.write(b)
    def reply(self,obj,code=200):self.send(code,'application/json',json.dumps(obj,ensure_ascii=False).encode())
    def do_GET(self):
        if self.headers.get('Host')!=HOST:return self.send_error(403)
        page=urlparse(self.path).path
        if page=='/':return self.send(200,'text/html; charset=utf-8',(HERE/'index.html').read_bytes())
        if page=='/app.js':return self.send(200,'text/javascript; charset=utf-8',(HERE/'app.js').read_bytes())
        if page=='/batch':return self.reply(listing())
        if page.startswith('/media/'):
            item=index().get(page.split('/')[-1])
            if not item or not item['master']:return self.send_error(404)
            f=safe(item['master']);n=f.stat().st_size
            spec=self.headers.get('Range')
            lo,hi=0,n-1
            if spec:
                m=re.fullmatch('bytes=(\\d+)-(\\d*)',spec)
                if not m:return self.send_error(416)
                lo=int(m[1]);hi=min(hi,int(m[2] or hi))
                if lo>hi:return self.send_error(416)
            self.send_response(206 if spec else 200)
            if spec:self.send_header('Content-Range',f'bytes {lo}-{hi}/{n}')
            self.send_header('Accept-Ranges','bytes');self.send_header('Content-Type','video/mp4')
            self.send_header('Content-Length',str(hi-lo+1));self.send_header('Cache-Control','no-store');self.end_headers()
            try:
                with f.open('rb') as stream:
                    stream.seek(lo)
                    while lo<=hi:
                        b=stream.read(min(hi-lo+1,262144))
                        if not b:break
                        self.wfile.write(b);lo+=len(b)
            except (BrokenPipeError,ConnectionResetError):pass
            return
        self.send_error(404)
    def do_POST(self):
        if self.path!='/submit' or self.headers.get('Host')!=HOST or self.headers.get('Origin')!='http://'+HOST or self.headers.get('X-Astra')!=TOKEN:return self.send_error(403)
        try:
            n=int(self.headers['Content-Length'])
            if not 0<n<=500000:raise ValueError('Bad request')
            todo=apply(json.loads(self.rfile.read(n)))
        except (ValueError,KeyError,TypeError,StopIteration,OSError) as ex:return self.reply({'error':str(ex) or 'Unverified review'},409)
        self.reply({'queued':len(todo)})
        if todo:threading.Thread(target=process,args=(todo,),daemon=False).start()
    def log_message(self,*a):pass
if __name__=='__main__':
    index()
    with ThreadingHTTPServer(('127.0.0.1',PORT),Handler) as server:
        print('Astra dashboard at http://'+HOST,flush=True)
        if '--open' in sys.argv:webbrowser.open('http://'+HOST)
        server.serve_forever()
