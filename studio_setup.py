"""Prepare the verified writing index, or restore missing LFS data from a local team copy."""
import argparse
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


def restore(source):
    source=source.resolve()
    count=0
    for key,expected in FILES.items():
        dest,original=ROOT/key,source/key
        if not dest.resolve().is_relative_to(ROOT) or not original.resolve().is_relative_to(source):
            raise ValueError('Invalid asset path')
        if not dest.is_file() or dest.stat().st_size>256 or dest.is_symlink():
            continue
        if not dest.read_bytes().startswith(b'version https://git-lfs.github.com/spec/v1'):
            continue
        if matches(original,expected):
            with tempfile.TemporaryDirectory(dir=dest.parent) as tmp:
                copy=Path(tmp)/'verified'
                shutil.copyfile(original,copy)
                if not matches(copy,expected):
                    raise ValueError('Asset changed during copy')
                copy.replace(dest)
            count+=1
    print('Restored',count,'verified local LFS assets. Run python3 astra.py check for outstanding files.')


if __name__=='__main__':
    cli=argparse.ArgumentParser(description=__doc__)
    group=cli.add_mutually_exclusive_group(required=True)
    group.add_argument('--writing',action='store_true')
    group.add_argument('--restore-from',type=Path,metavar='LOCAL_FOLDER')
    args=cli.parse_args()
    if args.writing:prepare()
    else:restore(args.restore_from)
