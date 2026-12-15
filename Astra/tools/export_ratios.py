#!/usr/bin/env python3
"""Non-generative, resumable ratio exports; standard-library orchestration."""
import argparse
import concurrent.futures
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import time

VERSION='innovfix-ratio-editor-v1'
SIZES={'1x1':(1080,1080),'16x9':(1920,1080)}

def sha(path):
    h=hashlib.sha256()
    with Path(path).open('rb') as f:
        for block in iter(lambda:f.read(1024*1024),b''):h.update(block)
    return h.hexdigest()

def save(path,value):
    tmp=path.with_suffix('.tmp.json');tmp.write_text(json.dumps(value,indent=2)+'\n');tmp.replace(path)

def filter_graph(width,height):
    # Blur a small cover-cropped background before scaling up; the sharp source
    # is fitted independently, so captions/edges in the foreground are retained.
    bw,bh=(320,320) if width==height else (480,270)
    return (f'[0:v]split=2[bg][fg];'
      f'[bg]scale={bw}:{bh}:force_original_aspect_ratio=increase,crop={bw}:{bh},'
      f'boxblur=12:2,scale={width}:{height}:flags=bicubic,eq=brightness=-0.08:saturation=0.8,setsar=1[b];'
      f'[fg]scale={width}:{height}:force_original_aspect_ratio=decrease:force_divisible_by=2:flags=lanczos,setsar=1[f];'
      f'[b][f]overlay=(W-w)/2:(H-h)/2:shortest=1,setsar=1,format=yuv420p[v]')

def render(job,ffmpeg,output,old):
    source=Path(job['local_file']);name=job['upload_filename'];ratio=job['ratio'];w,h=SIZES[ratio]
    target=output/ratio/name;target.parent.mkdir(parents=True,exist_ok=True)
    key=ratio+'/'+name
    prior=old.get(key)
    if target.exists():
        if prior and prior.get('source_sha256')==job['sha256'] and prior.get('version')==VERSION and sha(target)==prior['sha256']:
            return prior
        raise RuntimeError(f'Unbound existing output, refusing overwrite: {target}')
    temporary=target.with_name(target.stem+'.part.mp4');log=output/'logs'/f'{ratio}-{target.stem}.log';log.parent.mkdir(exist_ok=True)
    command=[ffmpeg,'-hide_banner','-nostdin','-y','-filter_complex_threads','1','-i',str(source),'-filter_complex',filter_graph(w,h),'-map','[v]','-map','0:a:0?',
      '-map_metadata','-1','-c:v','libx264','-preset','fast','-crf','18','-pix_fmt','yuv420p','-threads','2','-c:a','copy','-movflags','+faststart',str(temporary)]
    started=time.time()
    with log.open('w') as f:result=subprocess.run(command,stdout=f,stderr=subprocess.STDOUT)
    if result.returncode:raise RuntimeError(f'FFmpeg failed for {key}; source untouched; see {log}')
    if not temporary.exists() or temporary.stat().st_size==0:raise RuntimeError(f'Empty output: {key}')
    temporary.replace(target)
    return {'key':key,'number':job['number'],'ratio':ratio,'file':str(target),'filename':name,'source_file':str(source),'source_sha256':job['sha256'],
      'sha256':sha(target),'bytes':target.stat().st_size,'width':w,'height':h,'version':VERSION,'audio_mode':'stream_copy','padding':'soft_blurred_same_source',
      'elapsed_seconds':round(time.time()-started,2),'status':'RENDERED_PENDING_MEDIA_QA','log':str(log)}

def main():
    parser=argparse.ArgumentParser();parser.add_argument('--manifest',required=True);parser.add_argument('--output',required=True);parser.add_argument('--ffmpeg');parser.add_argument('--workers',type=int,default=2);parser.add_argument('--limit',type=int)
    args=parser.parse_args();ffmpeg=args.ffmpeg or shutil.which('ffmpeg')
    if not ffmpeg:raise SystemExit('Supply --ffmpeg with an installed FFmpeg binary.')
    source_manifest=Path(args.manifest).resolve();output=Path(args.output).resolve();output.mkdir(parents=True,exist_ok=True)
    rows=json.loads(source_manifest.read_text())['records'];rows=rows[:args.limit] if args.limit else rows
    if len({r['upload_filename'] for r in rows})!=len(rows):raise SystemExit('Duplicate source filenames in manifest.')
    receipt_path=output/'exports.json';previous=json.loads(receipt_path.read_text()) if receipt_path.exists() else {'records':[]}
    old={r['key']:r for r in previous['records']}
    source_hashes={r['sha256'] for r in rows}
    # Retain prior bindings before writing the new progress receipt, including
    # during a resumed run that is interrupted before cached futures return.
    records={k:r for k,r in old.items() if r.get('source_sha256') in source_hashes and r.get('version')==VERSION};jobs=[]
    for r in rows:
        source=Path(r['local_file']).resolve();name=r['upload_filename']
        if Path(name).name!=name or not name.lower().endswith('.mp4'):raise SystemExit(f'Unsafe or non-MP4 filename: {name}')
        if sha(source)!=r['sha256']:raise SystemExit(f'Source changed: {source}')
        original=output/'9x16'/name;original.parent.mkdir(exist_ok=True)
        if not original.exists():shutil.copy2(source,original)
        if sha(original)!=r['sha256']:raise SystemExit(f'Original-copy hash mismatch: {original}')
        records['9x16/'+name]={'key':'9x16/'+name,'number':r['number'],'ratio':'9x16','file':str(original),'filename':name,'source_file':str(source),'source_sha256':r['sha256'],'sha256':r['sha256'],'bytes':original.stat().st_size,'status':'BIT_IDENTICAL_SOURCE_COPY','version':VERSION}
        requested_ratios=r.get('ratios',list(SIZES))
        if any(ratio not in SIZES for ratio in requested_ratios):raise SystemExit('Unsupported derived ratio requested.')
        jobs.extend([{**r,'ratio':ratio} for ratio in requested_ratios])
    def receipt():return {'version':VERSION,'source_manifest':str(source_manifest),'source_manifest_sha256':sha(source_manifest),'padding':'soft_blurred_same_source','records':sorted(records.values(),key=lambda r:(r['ratio'],r['number']))}
    save(receipt_path,receipt())
    failures=[]
    with concurrent.futures.ThreadPoolExecutor(max_workers=max(1,min(args.workers,4))) as pool:
        futures={pool.submit(render,j,ffmpeg,output,old):j for j in jobs}
        for future in concurrent.futures.as_completed(futures):
            j=futures[future]
            try:
                r=future.result();records[r['key']]=r;save(receipt_path,receipt());print(f"READY {r['key']} {r['bytes']}bytes",flush=True)
            except Exception as e:failures.append({'ratio':j['ratio'],'filename':j['upload_filename'],'error':str(e)});print(f"FAILED {j['ratio']}/{j['upload_filename']}: {e}",flush=True)
    final=receipt();final['failures']=failures;final['status']='RENDERED_PENDING_MEDIA_QA' if not failures else 'PARTIAL';save(receipt_path,final)
    print(json.dumps({'sources':len(rows),'files':len(records),'failures':len(failures)}),flush=True)
    if failures:raise SystemExit(1)

if __name__=='__main__':main()
