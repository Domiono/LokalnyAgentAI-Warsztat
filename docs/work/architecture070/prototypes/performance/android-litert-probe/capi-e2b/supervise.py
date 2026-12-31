"""Outer guest aggregate memory supervisor; exact disposable E2B emulator app only."""
import subprocess,time,re,json,pathlib,os,signal,sys
PKG='pl.bob.capie2b';WORKER=PKG+':worker'
CAP=2936012  # KiB, conservative floor(2.8 GiB): sum host+worker VmHWM
RESERVE=1048576
ADMIT=3984589 # ceil(3.8 GiB)
OUT=pathlib.Path('build/logs')
def adb(command,timeout=5):
    r=subprocess.run(['adb','shell',command],text=True,stdout=subprocess.PIPE,stderr=subprocess.PIPE,timeout=timeout)
    if r.returncode:raise RuntimeError('adb shell failed: '+r.stderr[-300:])
    return r.stdout.replace('\r','')
def single(s):
    if not s.strip():return 0
    values=s.split()
    if len(values)!=1 or not values[0].isdigit():raise RuntimeError('multiple or invalid PIDs')
    return int(values[0])
def process(pid):
    if not pid:raise RuntimeError('missing process')
    out=adb(f"run-as {PKG} sh -c 'cat /proc/{pid}/status; cat /proc/{pid}/stat'")
    fields={}
    for k in ("VmRSS","VmHWM"):
        m=re.search(r"^"+k+r":\s*(\d+)\s+kB",out,re.M)
        if not m:raise RuntimeError('process memory unavailable '+k)
        fields[k.lower()+"_kb"]=int(m.group(1))
    stat=out.strip().splitlines()[-1]; rest=stat[stat.rfind(')')+2:].split()
    if not stat.startswith(str(pid)+' (') or len(rest)<20 or not rest[19].isdigit():raise RuntimeError('PID start identity missing')
    return {'pid':pid,'start_ticks':int(rest[19]),**fields}
def sample():
    cmd="printf 'available=%s\\nhost=%s\\nworker=%s\\n' \"$(awk '/^MemAvailable:/{print $2}' /proc/meminfo)\" \"$(pidof "+PKG+" || true)\" \"$(pidof "+WORKER+" || true)\""
    lines=adb(cmd).strip().splitlines()
    fields=dict(l.split('=',1) for l in lines)
    if set(fields)!={'available','host','worker'} or not fields['available'].isdigit():raise RuntimeError('guest status absent')
    available=int(fields['available']);h=single(fields['host']);w=single(fields['worker'])
    if not w:return {'available_kb':available,'pid':0,'host_pid':h}
    if not h or h==w:raise RuntimeError('worker lacks distinct host')
    try:
        worker=process(w);host=process(h)
    except (RuntimeError,subprocess.TimeoutExpired):
        # Worker death raced read; only ignore independently confirmed absent worker.
        if str(w) not in adb("pidof "+WORKER+" || true").split():
            return {'available_kb':available,'pid':0,'host_pid':h}
        raise
    return {'available_kb':available,**worker,'host_pid':host['pid'],'host_start_ticks':host['start_ticks'],
            'host_vmrss_kb':host['vmrss_kb'],'host_vmhwm_kb':host['vmhwm_kb'],
            'aggregate_vmhwm_kb':host['vmhwm_kb']+worker['vmhwm_kb']}
def permit(s):
    p=s['pid']
    adb(f"run-as {PKG} sh -c 'umask 077; : > files/permit-{p}'")
def main(preflight=False):
    OUT.mkdir(parents=True,exist_ok=True)
    serial=subprocess.check_output(['adb','get-serialno'],text=True).strip()
    if not re.fullmatch(r'emulator-\d+',serial):raise RuntimeError('not disposable emulator')
    start=sample()
    if start['pid'] or start['host_pid'] or start['available_kb']<ADMIT:raise RuntimeError('admission denied before instrumentation')
    prefix='preflight-' if preflight else ''
    log=(OUT/(prefix+'instrumentation.txt')).open('w',encoding='utf8')
    command=['adb','shell','am','instrument','-w','-r']+(['-e','probe_only','true'] if preflight else [])+[PKG+'/.ProbeTest']
    child=subprocess.Popen(command,stdout=log,stderr=subprocess.STDOUT,text=True,start_new_session=True)
    seen=set();retired=set();active=None;host_ident=None;low=0;peak=0;worker_peak=0;host_peak=0;min_avail=start['available_kb'];begin=time.monotonic();last=begin;outcome='HOLD';count=0;gap=0;extremes={}
    try:
        with (OUT/(prefix+'memory.jsonl')).open('w',encoding='utf8') as trace:
            while child.poll() is None:
                if time.monotonic()-begin>(90 if preflight else 2700):raise RuntimeError('global deadline')
                s=sample();s['elapsed_s']=round(time.monotonic()-begin,3)
                trace.write(json.dumps(s)+'\n');trace.flush();count+=1
                if s['pid']:
                    gap=max(gap,time.monotonic()-last)
                    if active is not None and time.monotonic()-last>2:raise RuntimeError('guest memory samples too sparse')
                    ident=(s['pid'],s['start_ticks']);host=(s['host_pid'],s['host_start_ticks'])
                    if host_ident is not None and host_ident!=host:raise RuntimeError('instrumentation host changed')
                    host_ident=host
                    if ident in retired:raise RuntimeError('retired worker unexpectedly returned')
                    if active and active!=ident:retired.add(active)
                    active=ident
                    if s['aggregate_vmhwm_kb']>peak:extremes['peak']=dict(s)
                    if s['available_kb']<min_avail:extremes['minimum_available']=dict(s)
                    peak=max(peak,s['aggregate_vmhwm_kb']);worker_peak=max(worker_peak,s['vmhwm_kb']);host_peak=max(host_peak,s['host_vmhwm_kb']);min_avail=min(min_avail,s['available_kb'])
                    if peak>=CAP:raise RuntimeError('aggregate RSS high-water cap exceeded')
                    low=low+1 if s['available_kb']<RESERVE else 0
                    if low>=2:raise RuntimeError('guest reserve exhausted')
                    if ident not in seen:
                        if s['available_kb']<ADMIT:raise RuntimeError('worker admission insufficient')
                        permit(s);seen.add(ident)
                else:
                    if active:retired.add(active);active=None
                    low=0
                last=time.monotonic();time.sleep(0.1)
        if child.returncode!=0:raise RuntimeError('instrumentation exit nonzero')
        text=(OUT/(prefix+'instrumentation.txt')).read_text()
        result='NO_MODEL_MEMORY_PREFLIGHT_PASS' if preflight else 'MODEL_PROPOSALS_COMPLETE'
        count_expected=0 if preflight else 24
        if 'INSTRUMENTATION_RESULT: result='+result not in text or 'INSTRUMENTATION_CODE: -1' not in text or 'INSTRUMENTATION_RESULT: count='+str(count_expected) not in text:raise RuntimeError('incomplete instrumentation')
        if len(seen)!=(1 if preflight else 2) or sample()['pid']:raise RuntimeError('worker lifecycle not independently observed')
        outcome='COMPLETE'
    finally:
        if child.poll() is None:
            subprocess.run(['adb','shell','am','force-stop',PKG],capture_output=True,timeout=10)
            try:child.wait(timeout=10)
            except subprocess.TimeoutExpired:
                os.killpg(child.pid,signal.SIGTERM);child.wait(timeout=10)
        log.close()
        (OUT/(prefix+'supervision.json')).write_text(json.dumps({'status':outcome,'worker_identities':sorted(seen),'host_identity':host_ident,'peak_aggregate_vmhwm_kb':peak,'peak_worker_vmhwm_kb':worker_peak,'peak_host_vmhwm_kb':host_peak,'minimum_guest_memavailable_kb':min_avail,'aggregate_cap_kb':CAP,'reserve_kb':RESERVE,'seconds':round(time.monotonic()-begin,3),'sample_count':count,'max_sample_gap_s':round(gap,3),'extremes':extremes},indent=2))
    print('MODEL_SUPERVISION_COMPLETE',peak,min_avail)
if __name__=='__main__':main(sys.argv[1:]==['--preflight'])
