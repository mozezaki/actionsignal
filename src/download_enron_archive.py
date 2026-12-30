"""Download the CMU archive using validated resumable HTTP ranges (four workers)."""
import concurrent.futures
import hashlib
import json
import shutil
import time
import urllib.request
from pathlib import Path

URL='https://www.cs.cmu.edu/~enron/enron_mail_20150507.tar.gz'
ROOT=Path('data/external/enron_real_audit_v1')
CHUNK=4*1024*1024

def main():
    ROOT.mkdir(parents=True,exist_ok=True)
    target=ROOT/'enron_mail_20150507.tar.gz'
    if target.exists():raise FileExistsError('Archive exists; preserve and verify it')
    req=urllib.request.Request(URL,headers={'Range':'bytes=0-0','Accept-Encoding':'identity'})
    with urllib.request.urlopen(req,timeout=45) as r:
        if r.status!=206:raise ValueError('Server did not honor range request')
        total=int(r.headers['Content-Range'].split('/')[-1]);etag=r.headers.get('ETag')
        modified=r.headers.get('Last-Modified');first=r.read()
        if len(first)!=1:raise ValueError('Unexpected range response')
    prefix=ROOT/'source.part'
    prefix_size=prefix.stat().st_size if prefix.exists() else 0
    if prefix_size>total:raise ValueError('Existing prefix exceeds archive size')
    if prefix_size:
        with prefix.open('rb') as f:
            if f.read(1)!=first:raise ValueError('Prefix does not match source')
    chunks=ROOT/'download_chunks';chunks.mkdir(exist_ok=True)
    starts=list(range(prefix_size,total,CHUNK))
    def get(start):
        end=min(start+CHUNK,total)-1;dest=chunks/f'{start}-{end}.bin'
        if dest.exists():
            if dest.stat().st_size!=end-start+1:raise ValueError('Cached chunk length mismatch')
            return dest
        for attempt in range(3):
            try:
                headers={'Range':f'bytes={start}-{end}','Accept-Encoding':'identity'}
                if etag:headers['If-Range']=etag
                with urllib.request.urlopen(urllib.request.Request(URL,headers=headers),timeout=45) as r:
                    if r.status!=206 or r.headers.get('Content-Range')!=f'bytes {start}-{end}/{total}':
                        raise ValueError('Range response mismatch')
                    if etag and r.headers.get('ETag')!=etag:raise ValueError('Source ETag changed')
                    data=r.read(end-start+2)
                if len(data)!=end-start+1:raise ValueError('Truncated or oversized chunk')
                temp=dest.with_suffix('.part');temp.write_bytes(data);temp.replace(dest)
                return dest
            except (OSError,ValueError):
                if attempt==2:raise
                time.sleep(2)
    print(json.dumps({'prefix_bytes_reused':prefix_size,'total_bytes':total,'chunks':len(starts),'workers':4}),flush=True)
    done=0
    with concurrent.futures.ThreadPoolExecutor(max_workers=4) as pool:
        for path in pool.map(get,starts):
            done+=1
            if done%10==0:print(json.dumps({'chunks_completed':done,'total_chunks':len(starts)}),flush=True)
    assembled=ROOT/'assembled.part'
    if assembled.exists():raise FileExistsError('Prior assembly exists; inspect before retry')
    h=hashlib.sha256()
    with assembled.open('xb') as out:
        if prefix_size:
            with prefix.open('rb') as f:shutil.copyfileobj(f,out)
        for start in starts:
            end=min(start+CHUNK,total)-1
            with (chunks/f'{start}-{end}.bin').open('rb') as f:shutil.copyfileobj(f,out)
    if assembled.stat().st_size!=total:raise ValueError('Assembled length mismatch')
    with assembled.open('rb') as f:h=hashlib.file_digest(f,'sha256')
    assembled.rename(target)
    meta={'url':URL,'release':'2015-05-07','bytes':total,'sha256':h.hexdigest(),
        'etag':etag,'last_modified':modified,'prefix_bytes_reused':prefix_size,
        'transfer':'Validated Content-Range/ETag, four workers, 4MiB chunks',
        'runner_sha256':hashlib.sha256(Path(__file__).read_bytes()).hexdigest()}
    (ROOT/'source_manifest.json').write_text(json.dumps(meta,indent=2)+'\n',encoding='utf-8')
    print(json.dumps(meta),flush=True)

if __name__=='__main__':main()
