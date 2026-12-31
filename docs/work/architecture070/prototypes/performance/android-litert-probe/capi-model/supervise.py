"""Outer guest memory supervisor for one disposable emulator app only."""
import subprocess,time,re,json,pathlib,threading,os,signal
PKG='pl.bob.capimodel'
WORKER=PKG+':worker'
CAP=3984588 # KiB, floor(3.8 GiB)
RESERVE=1048576
ADMIT=5033165
OUT=pathlib.Path('build/logs')
def adb(command,timeout=5):
    r=subprocess.run(['adb','shell',command],text=True,stdout=subprocess.PIPE,stderr=subprocess.PIPE,timeout=timeout)
    if r.returncode:raise RuntimeError('adb shell failed: '+r.stderr[-300:])
    return r.stdout.replace('\r','')
def sample():
    s=adb("awk '/^MemAvailable:/{print $2}' /proc/meminfo; pidof "+WORKER+" || true")
    lines=s.strip().splitlines()
    if not lines or not lines[0].isdigit():raise RuntimeError('guest MemAvailable absent')
    available=int(lines[0])
    if len(lines)==1:return {'available_kb':available,'pid':0}
    pids=lines[1].split()
    if len(lines)!=2 or len(pids)!=1 or not pids[0].isdigit():raise RuntimeError('multiple or invalid worker PIDs')
    pid=int(pids[0])
    # Same disposable app UID reads real status/starttime, not launcher host RSS.
    cmd=f"run-as {PKG} sh -c 'cat /proc/{pid}/status; cat /proc/{pid}/stat'"
    try:out=adb(cmd)
    except (RuntimeError,subprocess.TimeoutExpired):
        # Death may race sample; require confirmed missing PID before ignoring.
        if str(pid) not in adb("pidof "+WORKER+" || true").split():
            return {'available_kb':available,'pid':0}
        raise
    fields={}
    for k in ("VmRSS","VmHWM"):
        m=re.search(r"^"+k+r":\s*(\d+)\s+kB",out,re.M)
        if not m:raise RuntimeError('worker memory unavailable '+k)
        fields[k.lower()+"_kb"]=int(m.group(1))
    stat=out.strip().splitlines()[-1]; rest=stat[stat.rfind(')')+2:].split()
    if not stat.startswith(str(pid)+' (') or len(rest)<20 or not rest[19].isdigit():raise RuntimeError("PID start identity missing")
    return {'available_kb':available,'pid':pid,'start_ticks':int(rest[19]),**fields}
def permit(s):
    if s['pid']<=0:raise ValueError('no worker')
    p=s['pid']
    adb(f"run-as {PKG} sh -c 'umask 077; : > files/permit-{p}'")
def main():
    OUT.mkdir(parents=True,exist_ok=True)
    serial=subprocess.check_output(['adb','get-serialno'],text=True).strip()
    if not re.fullmatch(r'emulator-\d+',serial):raise RuntimeError('not disposable emulator')
    start=sample()
    if start['pid'] or start['available_kb']<ADMIT:raise RuntimeError('admission denied before instrumentation')
    # Child stdout kept bounded by fixed instrumentation output. No user data.
    log=(OUT/'instrumentation.txt').open('w',encoding='utf8')
    child=subprocess.Popen(['adb','shell','am','instrument','-w','-r',PKG+'/.ProbeTest'],stdout=log,stderr=subprocess.STDOUT,text=True,start_new_session=True)
    seen=set(); retired=set(); active=None;low=0;peak=0;min_avail=start['available_kb'];begin=time.monotonic();last=begin; outcome='HOLD';count=0;gap=0;extremes={}
    try:
        with (OUT/'memory.jsonl').open('w',encoding='utf8') as trace:
            while child.poll() is None:
                now=time.monotonic()
                if now-begin>2700:raise RuntimeError('global 45 minute deadline')
                s=sample();s['elapsed_s']=round(time.monotonic()-begin,3)
                trace.write(json.dumps(s)+'\n');trace.flush();count+=1
                if s['pid']:
                    gap=max(gap,time.monotonic()-last)
                    if active is not None and time.monotonic()-last>2:raise RuntimeError('guest memory samples too sparse')
                    ident=(s['pid'],s['start_ticks'])
                    if ident in retired:raise RuntimeError('worker identity unexpectedly returned')
                    if active and active!=ident:
                        # One exact worker in pidof; old identity disappeared between samples.
                        retired.add(active)
                    active=ident
                    if s['vmhwm_kb']>peak:extremes['peak']=dict(s)
                    if s['available_kb']<min_avail:extremes['minimum_available']=dict(s)
                    peak=max(peak,s['vmhwm_kb']);min_avail=min(min_avail,s['available_kb'])
                    if s['vmhwm_kb']>=CAP:raise RuntimeError('RSS high-water cap exceeded')
                    low=low+1 if s['available_kb']<RESERVE else 0
                    if low>=2:raise RuntimeError('guest reserve exhausted')
                    if ident not in seen:
                        if s['available_kb']<ADMIT:raise RuntimeError('worker admission insufficient')
                        permit(s);seen.add(ident)
                else:
                    if active:retired.add(active);active=None
                    low=0
                last=time.monotonic()
                time.sleep(0.1)
        if child.returncode!=0:raise RuntimeError('instrumentation exit nonzero')
        text=(OUT/'instrumentation.txt').read_text()
        if 'INSTRUMENTATION_RESULT: result=MODEL_PROPOSALS_COMPLETE' not in text or 'INSTRUMENTATION_CODE: -1' not in text or 'INSTRUMENTATION_RESULT: count=24' not in text:raise RuntimeError('incomplete instrumentation')
        if len(seen)!=2 or sample()['pid']:raise RuntimeError('worker lifecycle not independently observed')
        outcome='COMPLETE'
    finally:
        if child.poll() is None:
            subprocess.run(['adb','shell','am','force-stop',PKG],capture_output=True,timeout=10)
            try:child.wait(timeout=10)
            except subprocess.TimeoutExpired:
                os.killpg(child.pid,signal.SIGTERM);child.wait(timeout=10)
        log.close()
        (OUT/'supervision.json').write_text(json.dumps({'status':outcome,'worker_identities':sorted(seen),'peak_worker_vmhwm_kb':peak,'minimum_guest_memavailable_kb':min_avail,'rss_cap_kb':CAP,'reserve_kb':RESERVE,'seconds':round(time.monotonic()-begin,3),'sample_count':count,'max_sample_gap_s':round(gap,3),'extremes':extremes},indent=2))
    print('MODEL_SUPERVISION_COMPLETE',peak,min_avail)
if __name__=='__main__':main()
