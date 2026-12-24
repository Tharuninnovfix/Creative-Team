"""Prepare the verified writing index, or restore missing LFS data from a local team copy."""
import argparse
from concurrent.futures import ThreadPoolExecutor
from urllib.parse import quote
import hashlib
import json
from pathlib import Path
import shutil
import subprocess
import tempfile

ROOT = Path(__file__).resolve().parent
BASE = '3433613f1993bd15acb03e0839afd87588f3b5e0'
URL = 'https://media.githubusercontent.com/media/krishnan-crypto/hima-reels-regional-studio/' + BASE
MANIFEST = json.loads((ROOT/'SNAPSHOT.json').read_text())
FILES = {f:(n,h) for f,n,h in MANIFEST['files']}


def matches(p, expected):
    if not p.is_file() or p.stat().st_size != expected[0]:
        return False
    digest = hashlib.sha256()
    with p.open('rb') as file:
        for chunk in iter(lambda:file.read(1024*1024), b''):
            digest.update(chunk)
    return digest.hexdigest()==expected[1]


def prepare():
    item = 'Astra/memory.sqlite'
    cache = ROOT/'.astra-local'
    cache.mkdir(exist_ok=True)
    dest = cache/'memory.sqlite'
    for p in (ROOT/item, dest):
        if matches(p,FILES[item]):
            print('Verified writing index',p)
            return
    if dest.exists() or (ROOT/item).stat().st_size>256:
        raise ValueError('Check the modified local index. No existing data was overwritten.')
    with tempfile.TemporaryDirectory(dir=cache) as tmp:
        src = Path(tmp)/'writing.sqlite'
        subprocess.run(['curl','-fsSL','--proto','=https','--proto-redir','=https','--retry','2',
                        URL+'/'+item,'-o',str(src)],check=True)
        if not matches(src,FILES[item]):
            raise ValueError('Writing index failed checksum verification.')
        src.rename(dest)
    print('Verified writing index',dest)


def pointer(path):
    return (path.is_file() and path.stat().st_size < 256 and
            path.read_bytes().startswith(b'version https://git-lfs.github.com/spec/v1'))


def restore(source, *, music_only=False):
    """Only install files that match the manifest and an existing LFS pointer."""
    source=source.resolve(strict=True)
    if not source.is_dir():
        raise ValueError('Choose a local checkout or an approved asset folder')
    count=0
    catalog = {}
    if music_only:
        songs=json.loads((ROOT/'Astra/approved/music/tracks.json').read_text())
        catalog={song['sha256']:name for name,song in songs.items()}
        if set(catalog) - {digest for size,digest in FILES.values()}:
            raise ValueError('Music catalog does not match the asset manifest')
    for key,expected in FILES.items():
        if music_only and expected[1] not in catalog:
            continue
        dest=ROOT/key
        size,digest=expected
        if dest.is_symlink() or not dest.resolve().is_relative_to(ROOT) or not pointer(dest):
            continue
        original_pointer=dest.read_bytes()
        if original_pointer.splitlines()[1:] != [f'oid sha256:{digest}'.encode(), f'size {size}'.encode()]:
            raise ValueError('Pointer and manifest disagree for '+key)
        candidates=[source/key, source/'.git/lfs/objects'/digest[:2]/digest[2:4]/digest]
        if music_only:
            candidates.append(source/dest.name)
        if key=='Astra/memory.sqlite':
            candidates.append(source/'.astra-local/memory.sqlite')
        for original in candidates:
            if not original.resolve().is_relative_to(source) or not matches(original,expected):
                continue
            with tempfile.TemporaryDirectory(dir=dest.parent) as tmp:
                copy=Path(tmp)/'verified'
                shutil.copyfile(original,copy)
                if not matches(copy,expected) or dest.read_bytes()!=original_pointer:
                    raise ValueError('Asset changed during copy')
                copy.replace(dest)
            count+=1
            break
    if music_only:
        missing=[Path(key).name for key,expected in FILES.items()
                 if expected[1] in catalog and not matches(ROOT/key,expected)]
        print('Restored',count,'verified music files.')
        if missing:
            raise SystemExit('Missing or mismatched originals: '+', '.join(missing))
        return
    print('Restored',count,'verified files. Run python3 astra.py check --core and python3 studio_setup.py --audit.')


def software():
    """Recover pinned, checksum-verified program dependencies only. No archive audio or video."""
    allowed={'.so','.metallib','.dylib'}
    def eligible(key):
        path=Path(key)
        return ((key.startswith('Astra/study/.asr-lib/') and path.suffix in allowed)
                or key=='Astra/study/.asr-compact/weights.safetensors'
                or (key.startswith('Astra/looks/') and path.suffix=='.png'))
    def recover(key):
        dest=ROOT/key
        if dest.is_symlink() or not dest.resolve().is_relative_to(ROOT):
            raise ValueError('Invalid dependency path')
        expected=FILES[key]
        if matches(dest,expected):
            return True
        if not pointer(dest):
            return False
        before=dest.read_bytes()
        if before.splitlines()[1:]!=[f'oid sha256:{expected[1]}'.encode(),f'size {expected[0]}'.encode()]:
            return False
        with tempfile.TemporaryDirectory(dir=dest.parent) as tmp:
            payload=Path(tmp)/'download'
            status=subprocess.run(['curl','-fsSL','--proto','=https','--proto-redir','=https',
                 '--connect-timeout','10','--max-time','180','--retry','2',
                 URL+'/'+quote(key),'-o',str(payload)])
            if status.returncode or not matches(payload,expected) or dest.read_bytes()!=before:
                return False
            shutil.copymode(dest,payload)
            payload.replace(dest)
        return True
    keys=[k for k in FILES if eligible(k)]
    with ThreadPoolExecutor(max_workers=5) as pool:
        failed=[k for k,ok in zip(keys,pool.map(recover,keys)) if not ok]
    print(len(keys)-len(failed),'dependencies and looks verified out of',len(keys))
    if failed:
        raise SystemExit('Unresolved dependencies: '+', '.join(failed))


def audit():
    """Check every tracked payload, distinguishing pointers from altered content."""
    missing=[]
    changed=[]
    for key,expected in FILES.items():
        path=ROOT/key
        if not path.resolve().is_relative_to(ROOT):
            raise ValueError('Path outside checkout')
        if key=='Astra/memory.sqlite' and pointer(path) and matches(ROOT/'.astra-local/memory.sqlite',expected):
            continue
        if not path.is_file() or pointer(path):
            missing.append(key)
        elif not matches(path,expected):
            changed.append(key)
    report=ROOT/'.astra-local/asset-audit.json'
    report.parent.mkdir(exist_ok=True)
    data=dict(verified=len(FILES)-len(missing)-len(changed),missing=missing,changed=changed)
    report.write_text(json.dumps(data,indent=2,ensure_ascii=False)+'\n')
    print(data['verified'],'verified,',len(missing),'unavailable,',len(changed),'changed. Report:',report)
    if missing or changed:
        raise SystemExit(1)


if __name__=='__main__':
    cli=argparse.ArgumentParser(description=__doc__)
    group=cli.add_mutually_exclusive_group(required=True)
    group.add_argument('--writing',action='store_true')
    group.add_argument('--software',action='store_true',help='Verify pinned Mac speech dependencies and looks')
    group.add_argument('--audit',action='store_true')
    group.add_argument('--restore-from',type=Path,metavar='LOCAL_FOLDER')
    group.add_argument('--restore-music',type=Path,metavar='LOCAL_FOLDER',help='Verify original tracks in a team checkout or a single local music folder')
    args=cli.parse_args()
    if args.writing:prepare()
    elif args.software:software()
    elif args.audit:audit()
    elif args.restore_music:restore(args.restore_music,music_only=True)
    else:restore(args.restore_from)
