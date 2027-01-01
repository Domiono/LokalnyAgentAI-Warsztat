"""Independent strict bounded parsing of actual private native QA receipt; no fake PASS."""
import pathlib,re,sys
def verify(path,worker_sha,worker_size):
    p=pathlib.Path(path)
    if p.stat().st_size>8192:raise ValueError('native proof size')
    lines=p.read_text().splitlines()
    expected=['worker_sha256='+worker_sha,'worker_bytes='+str(worker_size),'abi=x86_64']
    if lines[:3]!=expected or len(lines)!=11 or lines[3] not in ('page_size=4096','page_size=16384'):
        raise ValueError('source/ABI/page/result count')
    metrics={}
    for i,mode in ((4,'missing'),(5,'empty_gguf')):
        pat=r'PASS actual no-weight worker '+mode+r' new_sd_ctx=null generate_image=false images=null count=0 errors=([0-9]+) loader=([0-9]+) version=([0-9]+) maxrss_kib=([0-9]+) elapsed_ms=([0-9]+) output=none'
        m=re.fullmatch(pat,lines[i])
        if m is None:raise ValueError('actual native engine result')
        errors,loader,version,rss,elapsed=map(int,m.groups())
        if not (1<=errors<=100000 and 1<=loader+version<=100000 and 0<rss<=524288 and 0<=elapsed<=15000):
            raise ValueError('actual counters/memory/time not within QA bound')
        metrics[mode]=dict(errors=errors,loader=loader,version=version,maxrss_kib=rss,elapsed_ms=elapsed)
    if lines[6:9]!=['HOLD private_fixture_scope output=none']*3 or lines[9]!='HOLD unsupported_mode output=none' or lines[10]!='PASS permissionless native QA: actual missing/empty model load held, null generation held, corrupt/symlink/existing/unsupported held, no result written':
        raise ValueError('negative scope proof')
    return metrics
if __name__=='__main__':
    import json
    print(json.dumps({'status':'PASS actual native proof format and numeric checks (negative no-weight only)','metrics':verify(sys.argv[1],sys.argv[2],int(sys.argv[3]))},sort_keys=True))
