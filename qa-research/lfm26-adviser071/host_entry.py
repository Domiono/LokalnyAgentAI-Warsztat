"""Reviewed transient service entry. No weights unless both owned delegation and runner preflight pass."""
import base64, hashlib, json, os, pathlib, re, subprocess, sys
CG=pathlib.Path('/sys/fs/cgroup')
CAP=3758096384
RESERVE=1073741824
def check(ok,msg):
    if not ok: raise RuntimeError(msg)
def tokens(p): return sorted(p.read_text().split())
def controls():
    return {str(p.relative_to(CG)):tokens(p/'cgroup.subtree_control') for p in (CG,CG/'system.slice')}
def main():
    unit,source,snapshot=sys.argv[1:]
    check(re.fullmatch(r'lfm26-[0-9]{1,18}',unit) is not None,'unit name')
    check(os.geteuid()!=0,'service must be non-root')
    rel='/system.slice/'+unit+'.service/supervisor'
    check(pathlib.Path('/proc/self/cgroup').read_text().strip()=='0::'+rel,'unexpected cgroup membership')
    base=CG/rel.lstrip('/')
    service=base.parent
    check(service.parent==CG/'system.slice','unexpected ancestor')
    check(controls()==json.loads(snapshot),'shared controller change; HOLD')
    check(not (service/'cgroup.procs').read_text().strip(),'service inner node not empty')
    check({d.name for d in service.iterdir() if d.is_dir()}=={'supervisor'},'unexpected service descendants')
    check(set((base/'cgroup.procs').read_text().split())=={str(os.getpid())},'unrelated supervisor process')
    check('memory' in tokens(service/'cgroup.controllers'),'memory delegation absent')
    # ONLY inside service's private owned subtree, never ancestor/system.slice or root.
    if 'memory' not in tokens(service/'cgroup.subtree_control'):
        (service/'cgroup.subtree_control').write_text('+memory')
    check('memory' in tokens(service/'cgroup.subtree_control'),'unit memory control missing')
    parent=service/'evaluation'
    parent.mkdir()
    check('memory' in tokens(parent/'cgroup.controllers'),'child memory controller unavailable')
    (parent/'cgroup.subtree_control').write_text('+memory')
    check('memory' in tokens(parent/'cgroup.subtree_control'),'child delegation unavailable')
    check(controls()==json.loads(snapshot),'shared controller changed; HOLD')
    runtime=pathlib.Path(os.environ['RUNTIME_DIRECTORY'])
    check(runtime==pathlib.Path('/run')/unit,'unexpected runtime path')
    proof=runtime/'proof'
    env={'PATH':'/usr/bin:/bin','HOME':str(runtime),'TMPDIR':str(runtime),'PYTHONNOUSERSITE':'1','PYTHONDONTWRITEBYTECODE':'1'}
    print('LFM26: NONROOT_DELEGATION_OK; sandbox preflight still required',flush=True)
    rc=1
    try:
        # timeout enforced by both service and runner, no retry.
        rc=subprocess.run(['/usr/bin/python3','-I',str(pathlib.Path(source)/'runner.py'),'--delegated-parent',str(parent),'--proof',str(proof),'--reviewed-research-permit','LFM26-PERSONAL-RESEARCH-ONLY'],env=env,stdin=subprocess.DEVNULL,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL).returncode
    finally:
        # Runner emits local synthetic proof only. Encode whitelisted files, never weights or arbitrary file tree.
        for n in ('status.json','cleanup.json','lifecycle.jsonl','results.jsonl','metrics.json','provenance.json'):
            p=proof/n
            if p.is_file() and not p.is_symlink() and p.stat().st_size<=512*1024:
                data=p.read_bytes()
                print(f'LFM26_PROOF {n} {len(data)} {hashlib.sha256(data).hexdigest()}',flush=True)
                encoded=base64.b64encode(data).decode('ascii')
                for i in range(0,len(encoded),4096): print(encoded[i:i+4096],flush=True)
                print('LFM26_END',flush=True)
        check((parent/'cgroup.events').read_text().split('populated ')[1].splitlines()[0]=='0','evaluation cgroup still populated')
        check(not any(d.is_dir() for d in parent.iterdir()),'evaluation child not removed')
        parent.rmdir()
    check(controls()==json.loads(snapshot),'shared controller changed')
    check(rc==0,'runner HOLD')
    print('LFM26: COMPLETE_UNSCORED',flush=True)
if __name__=='__main__':
    try: main()
    except Exception as e:
        # Only fixed trusted exception message. No model content, private file data or headers.
        print('LFM26: HOLD '+type(e).__name__,flush=True)
        sys.exit(1)
