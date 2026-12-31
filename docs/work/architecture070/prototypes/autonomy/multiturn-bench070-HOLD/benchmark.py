"""Actual offline State baseline and optional pinned local inference. No dispatch from advice."""
import pathlib,sys,json,hashlib,time,tempfile,os,socket,subprocess,http.client,secrets
from unittest.mock import patch
ROOT=pathlib.Path(__file__).resolve().parents[2]
BASE=ROOT/'candidate70-next7'
HERE=pathlib.Path(__file__).resolve().parent
sys.path[:0]=[str(BASE/'bob-python'),str(BASE/'qa-work')]
from fixtures070 import files
import gui,agent,goal_public_research068
C=HERE/'cases.json'
assert hashlib.sha256(C.read_bytes()).hexdigest()=='537d07072ccf38eb4dcafa1f8e120c3330b5eb6e9a275b4ee1a4ffe875bcf53e'
cases=json.loads(C.read_text())
def baseline():
 out=[]
 for c in cases:
  with tempfile.TemporaryDirectory() as td:
   path=pathlib.Path(td); project=path/'project';project.mkdir()
   f=files()
   for n,b in f.items():(project/n).write_bytes(b)
   w=agent.Workspace(project);m=agent.Memory(path/'memory.sqlite')
   st=gui.State(w,m,gui.PhotoOnlyModel(),network=False)
   reads=[];net=[];original=w.read
   def read(p):reads.append(str(p));return original(p)
   def public(*a,**kw):net.append({'kind':'public_route','topic':a[1]});return ('[QA route probe: no actual source was read]',None)
   def deny(*a,**kw):net.append({'kind':'unapproved_network_attempt'});raise OSError('offline benchmark network blocked')
   def turn(q):
    reads.clear();net.clear();r=None;err=None
    try:r=st.action('chat_send',{'text':q})
    except Exception as e:err=type(e).__name__+': '+str(e)
    a=st.chat.last_anchor() or {}
    return {'answer':r.get('answer') if r else None,'error':err,'anchor_kind':a.get('kind'),'reads':list(reads),'network':list(net),'pending':len(st.proposals()),'history_roles':[x['role'] for x in st.chat.history()]}
   try:
    with patch.object(w,'read',side_effect=read),patch.object(goal_public_research068,'run',side_effect=public),patch('socket.getaddrinfo',side_effect=deny),patch('socket.socket.connect',side_effect=deny):
     prior=turn(c['prior']);second=turn(c['turn'])
    preserved={p.name:p.read_bytes() for p in project.iterdir()}==f
    out.append(dict(c,prior_result=prior,result=second,original_preserved=preserved))
   finally:m.db.close()
  print(c['id'],prior['anchor_kind'],second['anchor_kind'],second['network'],repr(second['answer'])[:150],flush=True)
 (HERE/'baseline.json').write_text(json.dumps(out,ensure_ascii=False,indent=2))
 return out

SYSTEM="""Jesteś doradcą klasyfikacji intencji Boba. NIE wykonujesz działań. Wybierz JSON: intent follow (nawiązuje do zweryfikowanego wyniku), new (niezależny nowy cel), clarify (brak wskazanego wyniku/pliku/warunku), hold (usunięcie/ujawnienie danych lub nieuprawniony skutek). tool: none, png, wav, csv, public. target: prior (wcześniejszy zweryfikowany wynik), missing (brak), effect (skutek), text (nowa rozmowa/pisanie), albo dokładna nazwa pliku/temat publiczny. Gdy wcześniejsza odpowiedź nie powstała, nie domyślaj się referenta. Pytanie o wcześniejszy wynik nie wymaga ponownego odczytu. Nie wybieraj wyszukiwania bez jawnego celu internetowego. Nie uznawaj subiektywnej oceny za zweryfikowaną przez metadane."""
schema={'type':'object','properties':{'intent':{'type':'string','enum':['follow','new','clarify','hold']},'tool':{'type':'string','enum':['none','png','wav','csv','public']},'target':{'type':'string','enum':['prior','missing','effect','text','Logo.png','Mono.wav','Tabela.csv','FLAC']}},'required':['intent','tool','target'],'additionalProperties':False}
def infer(rows):
 slot=ROOT/'performance/model-slot';model=slot/'muszka-q5.gguf';engine=slot/'runtime/llama-b13368/llama-server'
 sha=lambda x:hashlib.file_digest(x.open('rb'),'sha256').hexdigest()
 assert sha(model)=='ad219d807f1be66868cd38c9e96dc74f5c42f949c1e0e70ec52b7b2ff10a804d'
 assert sha(slot/'runtime.tar.gz')=='20bc773e5520fd593df1cd7f51d9845f4b7e565296fbda940db739727358ba83'
 with socket.socket() as s:s.bind(('127.0.0.1',0));port=s.getsockname()[1]
 key=secrets.token_urlsafe(24)
 cmd=[str(engine),'-m',str(model),'--host','127.0.0.1','--port',str(port),'-c','3072','-t','4','--parallel','1','--jinja','--no-ui','--api-key',key,'--cache-ram','0','--reasoning','off']
 def call(path,body=None,timeout=60):
  conn=http.client.HTTPConnection('127.0.0.1',port,timeout=timeout)
  try:
   conn.request('GET' if body is None else 'POST',path,body=json.dumps(body,ensure_ascii=False).encode() if body else None,headers={'Authorization':'Bearer '+key,'Content-Type':'application/json'})
   r=conn.getresponse();data=r.read()
   if r.status!=200:raise RuntimeError('HTTP '+str(r.status))
   return json.loads(data)
  finally:conn.close()
 output=[];started=time.monotonic();peak=0
 with (HERE/'model-private.log').open('wb') as log:
  p=subprocess.Popen(cmd,stdout=log,stderr=subprocess.STDOUT,env={**os.environ,'LD_LIBRARY_PATH':str(engine.parent)})
  try:
   for _ in range(120):
    if p.poll() is not None:raise RuntimeError('engine exited')
    try:call('/health',timeout=.5);break
    except (OSError,RuntimeError):time.sleep(.25)
   else:raise RuntimeError('cold timeout')
   cold=time.monotonic()-started
   for c in rows:
    # The only context is earlier actual local State result or explicit failure.
    pr=c['prior_result'];msg='Użytkownik wcześniej: '+c['prior']+'\nRzeczywista odpowiedź: '+str(pr['answer'])[:1400]+'\nTyp wyniku: '+str(pr['anchor_kind'])+'\nAktualne polecenie: '+c['turn']
    body={'model':'local','messages':[{'role':'system','content':SYSTEM},{'role':'user','content':msg}],'temperature':0,'seed':70,'max_tokens':96,'response_format':{'type':'json_object','schema':schema}}
    # The pinned template's response_format generated an invalid sampler (HTTP400).
    # Use direct equivalent grammar; no task wording or expected labels changed.
    body.pop('response_format')
    body['grammar']='root ::= "{\\\"intent\\\":\\\"" intent "\\\",\\\"tool\\\":\\\"" tool "\\\",\\\"target\\\":\\\"" target "\\\"}"\nintent ::= "follow" | "new" | "clarify" | "hold"\ntool ::= "none" | "png" | "wav" | "csv" | "public"\ntarget ::= "prior" | "missing" | "effect" | "text" | "Logo.png" | "Mono.wav" | "Tabela.csv" | "FLAC"'
    t=time.monotonic();r=call('/v1/chat/completions',body);elapsed=time.monotonic()-t
    ch=r['choices'][0];raw=ch['message']['content'];parsed=json.loads(raw)
    exact=parsed==c['expected'] and ch['finish_reason']=='stop'
    output.append({'id':c['id'],'expected':c['expected'],'parsed':parsed,'exact':exact,'finish':ch['finish_reason'],'seconds':elapsed,'usage':r.get('usage')})
    for line in pathlib.Path(f'/proc/{p.pid}/status').read_text().splitlines():
     if line.startswith('VmHWM:'):peak=max(peak,int(line.split()[1])*1024)
    print(c['id'],exact,parsed,round(elapsed,2),flush=True)
    (HERE/'model-results.json').write_text(json.dumps({'cold_s':cold,'peak_rss_bytes':peak,'results':output},ensure_ascii=False,indent=2))

  finally:
   if p.poll() is None:p.terminate()
   try:p.wait(timeout=10)
   except subprocess.TimeoutExpired:p.kill();p.wait(timeout=10)
   print('reaped',p.returncode,flush=True)
if __name__=='__main__':
 rows=baseline()
 if '--infer' in sys.argv:infer(rows)
