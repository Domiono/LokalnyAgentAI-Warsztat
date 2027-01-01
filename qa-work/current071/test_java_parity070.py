import os,subprocess,tempfile,hashlib,json
from pathlib import Path
from fixtures070 import state
from test_native_methods_windows070 import png,wav
from fresh_criteria070 import compile_current
from auth070 import Auth
import controller070 as ctl,providers070
L=Path(__file__).with_name('locked.json');assert hashlib.sha256(L.read_bytes()).hexdigest()=='c0a337d6ce15c31d2e0efa7e90993084eba4c1d18dd8e5632d2f8cc4b3dbdb23'
files={'Glos.wav':wav(8000,1),'Echo.wav':wav(22050,2),'Plakat.png':png(400,220),'Miniatura.png':png(96,160),'Raport.csv':b'Nazwa,Cena\nA,1\nB,2\nC,3\n','Ustawienia.json':b'{"n":1}','Changed.wav':wav(22050,1)}
with tempfile.TemporaryDirectory() as d:
 root=Path(d)/'project';root.mkdir()
 for n,b in files.items():(root/n).write_bytes(b)
 cp=os.environ['BOB_NATIVE_TEST_CP'];assert cp and all(Path(x).exists() for x in cp.split(os.pathsep))
 j=subprocess.run(['java','-cp',cp,'pl.localagent.ai.TestFreshCriteria070',str(root),str(Path(d)/'store'),str(L)],capture_output=True,text=True)
 assert j.returncode==0,(j.stdout,j.stderr)
 actual=[json.loads(line[5:]) for line in j.stdout.splitlines() if line.startswith('CASE ')];assert len(actual)==12
 ss,mem=state(root)
 try:
  for x,y in zip(json.loads(L.read_text()),actual):
   assert x['id']==y['id'];p=compile_current(ss.chat,x['text'],explicit_fresh_host=True)
   if x['expected'] is None:assert p is None and y=={'id':x['id'],'held':True,'snapshots':0};print(x['id'],'held');continue
   plan,reg=p;assert plan==y['plan'],(x['id'],plan,y['plan']);result=ctl.run(plan,reg,ctl.Store(ss.chat,Auth(os.urandom(32)),key='java_parity_'+x['id']),expected=plan);assert result==y['result'],(x['id'],result,y['result']);print(x['id'],'exact signed plan+result equality',y['snapshots'],'Java snapshots')
  legacy=[json.loads(line[7:]) for line in j.stdout.splitlines() if line.startswith('LEGACY ')];assert len(legacy)==12
  count=0
  for x,y in zip(json.loads(L.read_text()),legacy):
   assert x['id']==y['id'];p=providers070.prepare(ss.chat,x['baseline_read'],'Czy te wyniki spełniają warunki: '+x['text'])
   if not p:assert y=={'id':x['id'],'held':True};continue
   plan,reg=p;assert plan==y['plan'];result=ctl.run(plan,reg,ctl.Store(ss.chat,Auth(os.urandom(32)),key='legacy_java_parity_'+x['id']),expected=plan);assert result==y['result'];count+=1
  assert count==4;print('PASS legacy 4/12 exact supported plan+receipt, 8/12 held as before')
 finally:mem.db.close()
 assert {x.name:x.read_bytes() for x in root.iterdir()}==files
 print(j.stdout.splitlines()[-1]);print('PASS old locked twelve, Java/Python exact plan+receipt, original bytes retained')
