"""Synthetic only, no network/weights/runtime."""
import errno,json,os,subprocess,sys,threading
from pathlib import Path
def need(v,m):
    if not v:raise RuntimeError(m)
def status(n):
    return next(s.split(':',1)[1].strip() for s in Path('/proc/self/status').read_text().splitlines() if s.startswith(n+':'))
def controls():
    out=[];t=threading.Thread(target=lambda:out.append(1));t.start();t.join(2)
    need(out==[1] and not t.is_alive(),'native thread')
    try:
        p=os.fork()
        if p==0:os._exit(7)
        os.waitpid(p,0)
        raise RuntimeError('fork not denied')
    except PermissionError as e:need(e.errno==errno.EPERM,'fork errno')
    try:
        p=subprocess.Popen([sys.executable,'-I','-c','raise SystemExit(7)'])
        p.wait(timeout=2);raise RuntimeError('spawn not denied')
    except PermissionError as e:need(e.errno==errno.EPERM,'spawn errno')
    return {'threads':True,'fork_denied':True,'spawn_denied':True,'filters':int(status('Seccomp_filters')),'no_new_privs':status('NoNewPrivs')=='1'}
def emit(o):print(json.dumps(o,separators=(',',':'),sort_keys=True),flush=True)

def main():
    mode,nonce=sys.argv[1:];need(mode=='model' and len(nonce)==32,'mode')
    p=controls();need(p['filters']>=2 and p['no_new_privs'],'child filter')
    need(os.getpid()>1 and os.getppid()==1 and os.getuid()==os.geteuid()==65534,'child owner')
    target=Path('/work/runtime/llama-b13368/llama-server')
    import hashlib
    with target.open('rb') as f:need(hashlib.file_digest(f,'sha256').hexdigest()=='83e9fb9dc312deff07f9fc13b8d1d1bba6c0f4831e0120f48ce020832ab2b006','server digest')
    emit({'phase':'CHILD_READY','nonce':nonce,'pid':os.getpid(),**p})
    need(sys.stdin.buffer.readline(64)==('RUN '+nonce+'\n').encode(),'run binding')
    # No model argument, no runtime API, no listening socket. Native dynamic
    # loader path stays the verified extraction directory and fixed system libs.
    args=[str(target),'--model','/input/granite-4.2-3b-Q4_K_M.gguf','--host','127.0.0.1','--port','18080','--api-key',nonce,'--ctx-size','2048','--threads','2','--threads-batch','2','--batch-size','64','--ubatch-size','64','--parallel','1','--n-gpu-layers','0','--cache-ram','0','--reasoning','off','--no-context-shift','--no-warmup','--no-webui','--jinja','--no-repack']
    os.execve(str(target),args,{'PATH':'/usr/bin:/bin','HOME':'/tmp','LANG':'C','LD_LIBRARY_PATH':str(target.parent),'OMP_NUM_THREADS':'2'})
if __name__=='__main__':main()
