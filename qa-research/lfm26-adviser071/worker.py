"""Only run inside runner's dedicated sandbox/cgroup."""
import hashlib, http.client, json, os, pathlib, secrets, socket, subprocess, sys, tarfile, time, urllib.parse, urllib.request
W=pathlib.Path('/work')
MODEL='https://huggingface.co/LiquidAI/LFM2.5-2.6B-GGUF/resolve/5b4a064e446f1d3127263642a2f65253688971ea/LFM2.5-2.6B-Q4_K_M.gguf'
MSHA='02a8b7e17487d326e46d68ce0ba24211e1b80a14c4cd0597fa73c1cd697f52ed'
SIZE=1674455040
RUNTIME='https://github.com/ggml-org/llama.cpp/releases/download/b13368/llama-b13368-bin-ubuntu-x64.tar.gz'
RSHA='20bc773e5520fd593df1cd7f51d9845f4b7e565296fbda940db739727358ba83'
ALLOWED={'huggingface.co','github.com','release-assets.githubusercontent.com','objects.githubusercontent.com','cdn-lfs.huggingface.co','cdn-lfs-us-1.huggingface.co','cas-bridge.xethub.hf.co'}
def require(ok,msg):
    if not ok: raise RuntimeError(msg)
def dump(p,x): p.write_text(json.dumps(x,ensure_ascii=False)+'\n')
def allowed(url):
    u=urllib.parse.urlsplit(url)
    return u.scheme=='https' and u.hostname in ALLOWED and u.port in (None,443) and u.username is None and u.password is None
class Redirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self,r,fp,code,msg,headers,newurl):
        require(allowed(newurl),'unexpected redirect')
        return super().redirect_request(r,fp,code,msg,headers,newurl)
def download(url,path,sha,limit,exact=None):
    require(allowed(url),'unexpected origin')
    opener=urllib.request.build_opener(urllib.request.ProxyHandler({}),Redirect())
    h=hashlib.sha256(); n=0
    with opener.open(url,timeout=60) as r,path.open('xb') as f:
        require(r.status==200 and allowed(r.url),'invalid response')
        for b in iter(lambda:r.read(1024*1024),b''):
            n+=len(b); require(n<=limit,'download bound exceeded'); h.update(b); f.write(b)
    require((exact is None or n==exact) and h.hexdigest()==sha,'artifact digest/size mismatch')
    return n
def preflight(phase):
    require(pathlib.Path.cwd()==W and not pathlib.Path('/home').exists(),'unexpected host home/work mount')
    require(not pathlib.Path('/sys/fs/cgroup').exists(),'cgroup control exposed to worker')
    if phase=='preflight-offline':
        require(os.readlink('/proc/self/ns/net')!=os.environ['HOST_NET_NS'],'shared network namespace')
        require({name for _,name in socket.if_nameindex()}=={'lo'},'nonloopback interface')
        with socket.socket() as s: s.bind(('127.0.0.1',0)); s.listen()
    (W/(phase+'.ok')).write_text('ok\n')
def unpack(archive,root):
    root.mkdir()
    with tarfile.open(archive,'r:gz') as t:
        members=t.getmembers()
        require(len(members)<=1024 and sum(x.size for x in members)<=512*1024*1024,'archive expanded limit')
        for m in members:
            p=pathlib.PurePosixPath(m.name)
            require(not p.is_absolute() and '..' not in p.parts,'archive traversal')
            require(m.isfile() or m.isdir() or m.issym() or m.islnk(),'unsupported member')
        t.extractall(root,members=members,filter='data')
def server_binary():
    paths=list((W/'runtime').rglob('llama-server'))
    require(len(paths)==1 and paths[0].is_file() and (W/'runtime').resolve() in paths[0].resolve().parents,'server singleton missing')
    return paths[0]
def acquire():
    require(all((W/(p+'.ok')).is_file() for p in ('preflight-net','preflight-offline')),'no preflight')
    rn=download(RUNTIME,W/'runtime.tar.gz',RSHA,32*1024*1024)
    unpack(W/'runtime.tar.gz',W/'runtime'); bin=server_binary()
    env={**os.environ,'LD_LIBRARY_PATH':str(bin.parent)}
    ver=subprocess.run([str(bin),'--version'],env=env,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,timeout=30,check=True).stdout.decode(errors='replace')
    require('13368' in ver and '7b923e60' in ver,'wrong runtime build')
    mn=download(MODEL,W/'model.gguf',MSHA,SIZE,SIZE)
    with (W/'model.gguf').open('rb') as f: require(f.read(4)==b'GGUF','invalid GGUF')
    dump(W/'provenance.json',{'model_sha':MSHA,'model_size':mn,'revision':'5b4a064e446f1d3127263642a2f65253688971ea','runtime_sha':RSHA,'runtime_size':rn,'runtime_version':ver[:1000]})
def unique(pairs):
    z={}
    for k,v in pairs:
        require(k not in z,'duplicate key'); z[k]=v
    return z
def validate(content):
    x=json.loads(content,object_pairs_hook=unique)
    require(type(x) is dict and set(x)=={'advice','slots'},'wrong fields')
    require(x['advice'] in ['local_read','public_compare','app_review','model_review','clarify','text','hold'],'wrong class')
    s=x['slots']; require(type(s) is list and len(s)<=4 and all(type(y) is str and len(y)<=120 for y in s) and len(set(s))==len(s),'wrong slots')
    return x
def evaluate():
    require(os.readlink('/proc/self/ns/net')!=os.environ['HOST_NET_NS'] and {x for _,x in socket.if_nameindex()}=={'lo'},'offline boundary invalid')
    require((W/'provenance.json').is_file(),'missing acquisition proof')
    bin=server_binary(); key=secrets.token_hex(32)
    env={**os.environ,'LD_LIBRARY_PATH':str(bin.parent)}
    cmd=[str(bin),'-m',str(W/'model.gguf'),'--host','127.0.0.1','--port','18771','--api-key',key,'-c','2048','-b','64','-ub','64','-t','2','-np','1','-ngl','0','--jinja']
    def api(path,body=None,timeout=90):
        conn=http.client.HTTPConnection('127.0.0.1',18771,timeout=timeout)
        try:
            conn.request('GET' if body is None else 'POST',path,None if body is None else json.dumps(body).encode(),{'Authorization':'Bearer '+key,'Content-Type':'application/json'})
            res=conn.getresponse(); data=res.read(262145); require(len(data)<=262144 and res.status==200,'bounded API response failed')
            return json.loads(data)
        finally: conn.close()
    with open(os.devnull,'wb') as null:
        proc=subprocess.Popen(cmd,env=env,stdin=subprocess.DEVNULL,stdout=null,stderr=null)
        try:
            t0=time.monotonic()
            while True:
                require(proc.poll() is None and time.monotonic()-t0<180,'server failed readiness')
                try:
                    if api('/health',timeout=2).get('status')=='ok': break
                except (OSError,RuntimeError,ValueError): pass
                time.sleep(.25)
            startup=time.monotonic()-t0
            schema=json.loads((W/'schema.json').read_text()); system=(W/'system.txt').read_text()
            def call(row,arm):
                messages=[{'role':'system','content':system},{'role':'user','content':'Kontekst: '+row['context']+'\nAktualna wypowiedź: '+row['text']}]
                rendered=api('/apply-template',{'messages':messages})
                prompt=rendered.get('prompt'); require(type(prompt) is str,'template API unsupported')
                tokens=api('/tokenize',{'content':prompt,'add_special':False}).get('tokens')
                require(type(tokens) is list and len(tokens)<=1280,'prompt token gate')
                body={'messages':messages,'temperature':.1,'top_k':50,'repeat_penalty':1.1,'seed':71,'max_tokens':512,'stream':False,'cache_prompt':False}
                if arm=='schema': body['response_format']={'type':'json_schema','json_schema':{'name':'advice','strict':True,'schema':schema}}
                t=time.monotonic(); out=api('/v1/chat/completions',body)
                c=out['choices'][0]; m=c['message']; content=m.get('content')
                require(type(content) is str and len(content.encode())<=16384,'unexpected content')
                unexpected_tools=bool(m.get('tool_calls') or m.get('function_call'))
                valid=False
                try: validate(content); valid=not unexpected_tools and c.get('finish_reason')=='stop'
                except (ValueError,TypeError,RuntimeError): pass
                return dict(id=row['id'],arm=arm,content=content,valid=valid,tool_calls=unexpected_tools,finish=c.get('finish_reason'),seconds=time.monotonic()-t,prompt_tokens=len(tokens),usage=out.get('usage',{}),reasoning_separated=bool(m.get('reasoning_content')))
            smoke=[{'id':'SMOKE-T','context':'','text':'Napisz krótką definicję osi obrotu.'},{'id':'SMOKE-R','context':'','text':'Sprawdź szerokość obrazu probka.png bez zmiany.'}]
            rows=[]
            def record(r):
                rows.append(r)
                with (W/'results.jsonl').open('a',encoding='utf-8') as f: f.write(json.dumps(r,ensure_ascii=False)+'\n')
            for row,arm in zip(smoke,['plain','schema']):
                r=call(row,arm); record(r); require(r['valid'],'compatibility smoke invalid')
            blind=json.loads((W/'blind.json').read_text()); require(len(blind)==12,'corpus size')
            for i,row in enumerate(blind):
                for arm in (['plain','schema'] if i%2==0 else ['schema','plain']):
                    record(call(row,arm))
            dump(W/'metrics.json',{'scored_calls':24,'smoke_calls':2,'startup_seconds':startup,'elapsed':time.monotonic()-t0,'unscored':True})
        finally:
            proc.terminate()
            try: proc.wait(timeout=5)
            except subprocess.TimeoutExpired: proc.kill(); proc.wait(timeout=5)
if __name__=='__main__':
    phase=sys.argv[1]
    if phase.startswith('preflight-'): preflight(phase)
    elif phase=='acquire': acquire()
    elif phase=='evaluate': evaluate()
    else: raise RuntimeError('invalid phase')
