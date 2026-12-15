"""HIMA Reel Studio. Archive reviews never authorize new production exports."""
import argparse
from datetime import date
from functools import lru_cache
import hashlib
from http.server import ThreadingHTTPServer
import json
from pathlib import Path
import re
import threading
import time
from urllib.parse import urlparse
import webbrowser

import drive
import ratio
import server as core

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
ARCHIVE_NAME = 'approved-35'
ARCHIVE = True
STORAGE = ROOT / '.astra-local/board' / ARCHIVE_NAME
LOCK = threading.Lock()


def read(path):
    return json.loads(path.read_text(encoding='utf-8'))


def configure(batch):
    global ARCHIVE, STORAGE
    if not re.fullmatch('[A-Za-z0-9_-]+', batch):
        raise ValueError('Invalid batch')
    ARCHIVE = batch == ARCHIVE_NAME
    core.BATCH = core.RUNS / batch
    STORAGE = ROOT / '.astra-local/board' / batch
    records()
    STORAGE.mkdir(mode=0o700, parents=True, exist_ok=True)


def records():
    if not ARCHIVE:
        return {k: x for k, x in core.index().items() if x.get('master')}
    rows = read(HERE / 'collection.json')['items']
    if any(not re.fullmatch('A[0-9]+', x['id']) for x in rows):
        raise ValueError('Invalid collection')
    return {x['id']: x for x in rows}


@lru_cache(maxsize=1024)
def verified(path, digest, size, modified):
    # Size and mtime invalidate the cache between playback range requests.
    if ratio.digest(path) != digest:
        raise ValueError('Video changed or missing. Check Git LFS and review the correct version.')
    return path


def source(x):
    digest = x['hash']
    if not re.fullmatch('[a-f0-9]{64}', digest):
        raise ValueError('Invalid video checksum')
    if ARCHIVE:
        path = (ROOT / x['master']).resolve()
        if not path.is_relative_to(ROOT / 'Astra'):
            raise ValueError('Invalid collection path')
        obj = ROOT / '.git/lfs/objects' / digest[:2] / digest[2:4] / digest
        if obj.is_file() and not obj.is_symlink():
            path = obj
    else:
        path = core.safe(x['master'])
    stat = path.stat()
    return verified(path, digest, stat.st_size, stat.st_mtime_ns)


def state():
    f = STORAGE / 'choices.json'
    return read(f) if f.is_file() else dict(revision=0, choices={})


@lru_cache(maxsize=1)
def original_choices():
    return {r['ref']: r['hash'] for r in read(HERE / 'history.json') if r['action'] == 'approve'}


def choice(s, x):
    saved = s['choices'].get(x['id'], {})
    if saved.get('hash') == x['hash']:
        return saved['decision']
    if ARCHIVE and original_choices().get(x['id']) == x['hash']:
        return 'approve'
    return 'pending'


def listing():
    s = state()
    items = []
    statuses = {} if ARCHIVE else {x['id']: x for x in core.listing()['items']}
    for key, x in records().items():
        status = statuses.get(key, {}).get('status', x['gate'])
        hint = '' if ARCHIVE or status == 'Ready' else status + ' · ' + x.get('note', '')
        items.append(dict(id=key, hash=x['hash'], lang=x['lang'], seconds=x['seconds'],
                          decision=choice(s, x), hint=hint, native=not ARCHIVE and status == 'Native check',
                          locked=not ARCHIVE and status in ('Delivered', 'Exporting')))
    return dict(items=items, archive=ARCHIVE, token=core.TOKEN, revision=s['revision'],
                message=s.get('message', ''))


def dispatch(accepted, dest, choices):
    if not accepted:
        return 'Review saved. No videos selected for delivery.'
    if ARCHIVE:
        return 'Private review saved. The Drive request is queued for the connected workspace.'
    rows = {x['id']: x for x in core.listing()['items']}
    todo, held = [], []
    for x in accepted:
        row = rows[x['id']]
        status = row['status']
        pick = dict(id=x['id'], hash=x['hash'])
        if status == 'Delivered' or (status == 'Exporting' and not row['interrupted']):
            continue
        if status in ('Drive pending', 'Folder needed', 'Export error', 'Exporting'):
            action = 'resume'
        elif status in ('Ready', 'Native check'):
            action = 'approve_and_submit'
            if status == 'Native check':
                pick['native'] = choices[x['id']].get('native') is True
        else:
            held.append(x['id'])
            continue
        try:
            todo.extend(core.apply(dict(action=action, items=[pick], destination=dest)))
        except (ValueError, KeyError, OSError):
            held.append(x['id'])
    if todo:
        threading.Thread(target=core.process, args=(todo,), daemon=False).start()
    msg = 'Export started. Reload for delivery status.' if todo else 'Review saved. No new exports.'
    if held:
        msg += ' Check QC or destination for ' + ', '.join(held) + '.'
    return msg


def save(req):
    with LOCK:
        s, index = state(), records()
        if req.get('revision') != s['revision']:
            raise ValueError('Another tab changed the review. Reload to continue.')
        s['revision'] += 1
        if req.get('action') == 'vote':
            x = index[req['id']]
            if x['hash'] != req['hash'] or req['decision'] not in ('approve', 'reject'):
                raise ValueError('Check this video version.')
            native = req.get('native') is True
            if not ARCHIVE:
                with core.db() as c:
                    status, _ = core.state(c, x)
                if status in ('Delivered', 'Exporting'):
                    raise ValueError('This version has already been submitted.')
                if req['decision'] == 'approve' and status == 'Native check' and not native:
                    raise ValueError('Confirm pronunciation for this video first.')
            if req['decision'] == 'approve':
                source(x)
            s['choices'][x['id']] = dict(hash=x['hash'], decision=req['decision'], at=time.time(), native=native)
            s['message'] = 'Saved on this device'
        elif req.get('action') == 'submit':
            expected = [dict(id=x['id'], hash=x['hash'], decision=choice(s, x)) for x in index.values()]
            if not expected or req['items'] != expected or any(x['decision'] == 'pending' for x in expected):
                raise ValueError('Review every current video and reload if the collection changed.')
            accepted = [index[t['id']] for t in expected if t['decision'] == 'approve']
            dest = req.get('destination', '').strip() if accepted else ''
            if accepted:
                drive.folder(dest)
            for x in accepted:
                source(x)
                if not ARCHIVE and x['gate'] == 'Native check' and not s['choices'][x['id']].get('native'):
                    raise ValueError('A fluent listener needs to confirm ' + x['id'])
            job = dict(archive=ARCHIVE, items=expected, destination=dest, at=time.time(),
                       accepted=[dict(id=x['id'], hash=x['hash'], language=x['lang'],
                                      stem=x['stem'], gate=x['gate']) for x in accepted])
            key = hashlib.sha256(json.dumps([expected, dest], sort_keys=True).encode()).hexdigest()
            jobfile = STORAGE / 'requests' / (key + '.json')
            if not jobfile.exists():
                ratio.save(jobfile, job)
            s['message'] = dispatch(accepted, dest, s['choices'])
        else:
            raise ValueError('Unknown request')
        ratio.save(STORAGE / 'choices.json', s)
        return dict(revision=s['revision'], message=s['message'])


def history():
    s, index = state(), records()
    if ARCHIVE:
        rows = read(HERE / 'history.json')
        for row in rows:
            if row['ref'] in index:
                row['action'] = choice(s, index[row['ref']])
    else:
        generated = date.fromtimestamp((core.BATCH / 'review.json').stat().st_mtime).isoformat()
        rows = []
        with core.db() as c:
            for x in index.values():
                status, _ = core.state(c, x)
                rows.append(dict(ref=x['id'], batch=core.BATCH.name, lang=x['lang'],
                                 date=generated, action=choice(s, x), uploads=3 if status == 'Delivered' else 0))
    return dict(catalog=rows)


class Handler(core.Handler):
    def media(self, key):
        x = records().get(key)
        return source(x) if x else None

    def do_GET(self):
        if self.headers.get('Host') != core.HOST:
            return self.send_error(403)
        path = urlparse(self.path).path
        if path == '/board':
            return self.reply(listing())
        if path == '/history':
            return self.reply(history())
        if path.startswith('/poster/'):
            x = records().get(path.split('/')[-1])
            if not x or not re.fullmatch('[a-f0-9]{64}', x['hash']):
                return self.send_error(404)
            poster = HERE / 'posters' / (x['id'] + '.jpg') if ARCHIVE else STORAGE / 'posters' / (x['hash'] + '.jpg')
            if not poster.is_file():
                try:
                    image = ratio.ff('-ss', '0.5', '-i', source(x), '-frames:v', '1',
                                     '-vf', 'scale=300:-2', '-f', 'image2pipe', '-vcodec', 'mjpeg', '-')
                    poster.parent.mkdir(exist_ok=True)
                    poster.write_bytes(image)
                except (ValueError, OSError):
                    return self.send_error(409, 'Check video and FFmpeg')
            return self.send(200, 'image/jpeg', poster.read_bytes())
        return super().do_GET()

    def do_POST(self):
        if (self.path != '/board' or self.headers.get('Host') != core.HOST or
                self.headers.get('Origin') != 'http://' + core.HOST or self.headers.get('X-Astra') != core.TOKEN):
            return self.send_error(403)
        try:
            size = int(self.headers['Content-Length'])
            if not 0 < size <= 500000:
                raise ValueError('Check submission size')
            req = json.loads(self.rfile.read(size))
            if not isinstance(req, dict):
                raise ValueError('Invalid submission')
            return self.reply(save(req))
        except (ValueError, KeyError, TypeError, OSError) as exc:
            return self.reply(dict(error=str(exc)[:220]), 409)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('batch', nargs='?', default=ARCHIVE_NAME)
    parser.add_argument('--open', action='store_true')
    args = parser.parse_args()
    configure(args.batch)
    with ThreadingHTTPServer(('127.0.0.1', core.PORT), Handler) as service:
        url = 'http://' + core.HOST
        print('HIMA Reel Studio at ' + url, flush=True)
        if args.open:
            webbrowser.open(url)
        service.serve_forever()


if __name__ == '__main__':
    main()
