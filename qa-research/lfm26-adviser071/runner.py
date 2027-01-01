"""Inert unless explicitly invoked with reviewed private delegation and permit.
Study only. No gold in this harness, no tool registry.
"""
import argparse, contextlib, hashlib, json, os, pathlib, re, secrets, select, shutil, socket, subprocess, sys, tempfile, time
CAP=3758096384
RESERVE=1073741824
ROOT=pathlib.Path(__file__).resolve().parent
PINS={"blind.json":"d22381ea1affa1036a415db05734831dea2773aeefa9eeedb5b5aacaf4d602d7","system.txt":"6ca48d5897113d48b20ed42f9715acc1f17b62149278b6ee79a5bff2d5770776","schema.json":"1191441b99347e6a593ddc5cdbecba0728eae86f64197671ff4bb82fc085852f","worker.py":"6f99c87757fcc7246a52819c8f5e329a795eada8c77890f370b4e60bd0a9c0ed"}
def require(ok,msg):
    if not ok: raise RuntimeError(msg)
def read_int(p): return int(p.read_text().strip())
def kv(p): return {k:int(v) for k,v in (x.split() for x in p.read_text().splitlines())}
def memavailable():
    for line in pathlib.Path('/proc/meminfo').read_text().splitlines():
        if line.startswith('MemAvailable:'): return int(line.split()[1])*1024
    raise RuntimeError('MemAvailable missing')
def digest(p):
    h=hashlib.sha256()
    with p.open('rb') as f:
        for b in iter(lambda:f.read(1024*1024),b''): h.update(b)
    return h.hexdigest()
def append(p,r):
    with p.open('a',encoding='utf-8') as f: f.write(json.dumps(r,ensure_ascii=False)+'\n')
def main():
    a=argparse.ArgumentParser()
    a.add_argument('--delegated-parent',type=pathlib.Path,required=True)
    a.add_argument('--proof',type=pathlib.Path,required=True)
    a.add_argument('--reviewed-research-permit',required=True)
    args=a.parse_args()
    require(args.reviewed_research_permit=='LFM26-PERSONAL-RESEARCH-ONLY','no reviewed permit')
    require(sys.platform=='linux' and hasattr(os,'pidfd_open'),'Linux pidfd required')
    mount=pathlib.Path('/sys/fs/cgroup')
    require((mount/'cgroup.controllers').is_file(),'cgroup v2 unavailable (no acquisition)')
    require('memory' in (mount/'cgroup.controllers').read_text().split(),'memory controller unavailable')
    parent=args.delegated_parent.resolve(strict=True)
    require(mount in parent.parents and parent!=mount,'exclusive delegated non-root parent required')
    require('memory' in (parent/'cgroup.subtree_control').read_text().split(),'memory not delegated')
    require(not (parent/'cgroup.procs').read_text().strip() and not any(x.is_dir() for x in parent.iterdir()),'delegated parent not exclusive/empty')
    require(memavailable()>=CAP+RESERVE,'insufficient reserve')
    for anc in [parent,*parent.parents]:
        if anc==mount.parent: break
        if (anc/'memory.max').is_file():
            lim=(anc/'memory.max').read_text().strip()
            if lim!='max': require(int(lim)-read_int(anc/'memory.current')>=CAP+RESERVE,'ancestor headroom insufficient')
    bwrap=shutil.which('bwrap')
    require(bool(bwrap),'bubblewrap missing; cannot isolate data/network')
    require(shutil.which('python3') and pathlib.Path('/usr/bin/python3').is_file(),'system Python required')
    require(all(digest(ROOT/name)==sha for name,sha in PINS.items()),'study source pin mismatch')
    require(not args.proof.exists(),'proof path already exists')
    args.proof.mkdir(parents=False)
    proof=args.proof.resolve()
    cg=parent/('lfm26-owned-'+secrets.token_hex(12))
    cg.mkdir(mode=0o700)
    try:
        for k,v in [('memory.max',str(CAP)),('memory.swap.max','0'),('memory.oom.group','1')]:
            (cg/k).write_text(v); require((cg/k).read_text().strip()==v,k+' readback mismatch')
        for k in ['memory.current','memory.peak','memory.events','cgroup.events','cgroup.procs','cgroup.kill']:
            require((cg/k).is_file(),k+' missing')
        require(os.access(cg/'cgroup.kill',os.W_OK),'cgroup.kill unavailable')
        require(not (cg/'cgroup.procs').read_text().strip(),'new group not empty')
        start=kv(cg/'memory.events')
        deadline=time.monotonic()+45*60
        with tempfile.TemporaryDirectory(prefix='lfm26-synthetic-') as d:
            work=pathlib.Path(d)
            for n in ('blind.json','system.txt','schema.json','worker.py'): shutil.copyfile(ROOT/n,work/n)
            os.chmod(work,0o700)
            def run(phase,net):
                require(time.monotonic()<deadline,'total deadline')
                cmd=[bwrap,'--unshare-all','--die-with-parent','--new-session','--cap-drop','ALL','--clearenv','--setenv','HOME','/tmp','--setenv','PATH','/usr/bin:/bin','--ro-bind','/usr','/usr','--proc','/proc','--dev','/dev','--tmpfs','/tmp','--bind',str(work),'/work','--chdir','/work']
                for x in ('/bin','/lib','/lib64','/sbin'):
                    if os.path.islink(x): cmd+=['--symlink',os.readlink(x),x]
                    elif os.path.isdir(x): cmd+=['--ro-bind',x,x]
                if net:
                    cmd+=['--share-net']
                    for x in ('/etc/resolv.conf','/etc/nsswitch.conf','/etc/hosts','/etc/ssl'):
                        if os.path.exists(x): cmd+=['--ro-bind',x,x]
                else: cmd+=['--setenv','HOST_NET_NS',os.readlink('/proc/self/ns/net')]
                cmd+=['/usr/bin/python3','-I','/work/worker.py',phase]
                def attach(): (cg/'cgroup.procs').write_text(str(os.getpid()))
                with open(os.devnull,'wb') as null:
                    # Trusted bootstrap waits for parent pidfd and exact cgroup membership
                    # before any sandbox command (including acquisition) can run.
                    readfd,writefd=os.pipe()
                    proc=None; fd=None
                    try:
                        bootstrap="import os,sys; f=int(sys.argv[1]); b=os.read(f,1); os.close(f); sys.exit(124) if b!=b'G' else os.execv(sys.argv[2],sys.argv[2:])"
                        proc=subprocess.Popen([sys.executable,'-I','-c',bootstrap,str(readfd),*cmd],stdin=subprocess.DEVNULL,stdout=null,stderr=null,preexec_fn=attach,pass_fds=(readfd,))
                        fd=os.pidfd_open(proc.pid)
                        require(proc.pid in [int(x) for x in (cg/'cgroup.procs').read_text().split()],'pid not in hard limit')
                        append(proof/'lifecycle.jsonl',{'phase':phase,'event':'start','pid':proc.pid,'monotonic':time.monotonic()})
                        os.write(writefd,b'G')
                    except BaseException:
                        if proc is not None: (cg/'cgroup.kill').write_text('1'); proc.wait(timeout=5)
                        if fd is not None: os.close(fd)
                        raise
                    finally:
                        os.close(readfd); os.close(writefd)
                    poller=select.poll(); poller.register(fd,select.POLLIN)
                    maxrss=0; minreserve=2**63-1
                    try:
                        while True:
                            pids=[int(x) for x in (cg/'cgroup.procs').read_text().split()]
                            # private cgroup filesystem not mounted in sandbox; no child migration/delegation.
                            require(not any(x.is_dir() for x in cg.iterdir()),'unexpected descendant cgroup')
                            rss=0
                            for pid in pids:
                                try:
                                    for line in pathlib.Path(f'/proc/{pid}/status').read_text().splitlines():
                                        if line.startswith('VmRSS:'): rss+=int(line.split()[1])*1024
                                except FileNotFoundError: pass
                            av=memavailable(); minreserve=min(minreserve,av); maxrss=max(maxrss,rss)
                            now=kv(cg/'memory.events')
                            require(rss<=CAP and av>=RESERVE and read_int(cg/'memory.peak')<=CAP,'RSS/charge/reserve limit')
                            require(all(now.get(k,0)==start.get(k,0) for k in ('oom','oom_kill','max','oom_group_kill')),'memory pressure')
                            if poller.poll(100): break
                            require(time.monotonic()<deadline,'deadline')
                        rc=proc.wait(timeout=5)
                        append(proof/'lifecycle.jsonl',{'phase':phase,'event':'terminal','returncode':rc,'max_rss_sum':maxrss,'min_available':minreserve,'memory_peak':read_int(cg/'memory.peak'),'events':kv(cg/'memory.events')})
                        require(rc==0,phase+' failed')
                        require(kv(cg/'cgroup.events')['populated']==0,'phase left processes')
                    except BaseException as e:
                        append(proof/'lifecycle.jsonl',{'phase':phase,'event':'abort','exception_type':type(e).__name__})
                        raise
                    finally:
                        os.close(fd)
                        if kv(cg/'cgroup.events')['populated']:
                            (cg/'cgroup.kill').write_text('1')
                        proc.wait(timeout=5)
                        stop=time.monotonic()+10
                        while kv(cg/'cgroup.events')['populated'] and time.monotonic()<stop: time.sleep(.05)
                        require(kv(cg/'cgroup.events')['populated']==0,'phase cleanup failed')
                        append(proof/'lifecycle.jsonl',{'phase':phase,'event':'cleanup','pid':proc.pid,'returncode':proc.returncode,'populated':0,'memory_peak':read_int(cg/'memory.peak'),'events':kv(cg/'memory.events')})
            # Both real sandbox modes tested before any download. Offline has no host network and no other user mount.
            run('preflight-net',True); run('preflight-offline',False)
            require((work/'preflight-net.ok').is_file() and (work/'preflight-offline.ok').is_file(),'sandbox proof missing')
            try:
                run('acquire',True)
                run('evaluate',False)
            finally:
                for n in ('results.jsonl','metrics.json','provenance.json'):
                    src=work/n
                    if src.is_file():
                        require(not src.is_symlink() and src.stat().st_size<=512*1024,'invalid proof file')
                        shutil.copyfile(src,proof/n)
            require(all((proof/n).is_file() for n in ('results.jsonl','metrics.json','provenance.json')),'missing proof')
            (proof/'status.json').write_text(json.dumps({'status':'evaluation_complete_unscored','memory_peak':read_int(cg/'memory.peak'),'events':kv(cg/'memory.events')})+'\n')
    except BaseException as e:
        # No model-generated text or acquisition URL/header in failure status.
        (proof/'status.json').write_text(json.dumps({'status':'HOLD','exception_type':type(e).__name__})+'\n')
        raise
    finally:
        if cg.exists():
            if (cg/'cgroup.kill').is_file(): (cg/'cgroup.kill').write_text('1')
            stop=time.monotonic()+10
            while kv(cg/'cgroup.events')['populated'] and time.monotonic()<stop: time.sleep(.05)
            require(kv(cg/'cgroup.events')['populated']==0,'cleanup failed: group populated')
            cg.rmdir()
            (proof/'cleanup.json').write_text('{"cgroup_empty":true,"cgroup_removed":true}\n')
if __name__=='__main__': main()
