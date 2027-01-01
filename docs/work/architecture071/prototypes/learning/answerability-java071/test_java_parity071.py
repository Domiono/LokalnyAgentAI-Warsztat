import json,tempfile,hashlib,subprocess,os
from pathlib import Path
import knowledge070 as k
from answerability071 import Field,Session
P=Path(__file__).resolve().parent
expected={'root':'185d10367f150d365b5f9262327ae1ee644872b9010de735ca052e24f23488ef','self':'4da61e1eefaf5172e4266bdf1108d2992d1448b8937853343a61f274ab2b3a7b','adversarial':'3fe7ada854d8bbcc55698489ad690deec3491c610966f71e5554173f1a84ebb9','markup':'07a4c87720ff1c07b5b98d134a34dc9d2bb823f12575e4723f69bc46234b4c5b'}
assert hashlib.sha256((P/'answerability071.py').read_bytes()).hexdigest()=='e2975608ea533a611cd017b96f560039f9a41ae345fe5fbe6c7ffbbca0aa9d92'
counts={};cp=os.environ['BOB_NATIVE_TEST_CP'];assert cp and all(Path(x).exists() for x in cp.split(os.pathsep))
for cohort,h in expected.items():
 corpus=P/(cohort+'-locked.json');assert hashlib.sha256(corpus.read_bytes()).hexdigest()==h;x=json.loads(corpus.read_text())
 with tempfile.TemporaryDirectory() as d:
  root=Path(d)/'sources';root.mkdir();scopes={};idx=k.Index(Path(d)/'python.sqlite')
  for name,docs in x['projects'].items():
   p=root/name;p.mkdir()
   for n,b in docs.items():(p/n).write_bytes(b.encode())
   s=k.Scope(name,k.LocalReader(p),tuple(docs),True);scopes[name]=s;idx.rebuild(s)
  j=subprocess.run(['java','-cp',cp,'pl.localagent.ai.TestAnswerability071',str(root),str(Path(d)/'java-store'),str(corpus)],text=True,capture_output=True,timeout=60)
  assert j.returncode==0,(j.stdout,j.stderr)
  jr=[json.loads(line[5:]) for line in j.stdout.splitlines() if line.startswith('CASE ')];assert len(jr)==len(x['holdout'])
  for q,y in zip(x['holdout'],jr):
   assert q['id']==y['id'];s=scopes[q['project']];allowed=q.get('authority',True)
   if not allowed:s=k.Scope(s.project,s.reader,s.manifest,False)
   f=Field(q['subject'],q['aspect'],q['kind'],q.get('unit',''));session=Session(idx,lambda:'host-turn');preview=session.review(s,q['question'],f,explicit_local=True);r=session.execute(preview['token'] if preview else '',s,q['question'],f,explicit_selection=True)
   assert r==y['result'],(cohort,q['id'],r,y['result']);assert r['status']==q.get('status','document_value') and r['answer']==q['expect'] and [z['path'] for z in r['citations']]==q['sources']
   print(cohort,q['id'],'exact full result+byte-span parity',r['status'],'actual Java reads',y['reads'])
  for name,docs in x['projects'].items():assert {f.name:f.read_bytes() for f in (root/name).iterdir()}=={n:b.encode() for n,b in docs.items()}
  for line in j.stdout.splitlines():
   if line.startswith('PASS'):print(line)
  idx.close();counts[cohort]=len(jr)
print('PASS exact full Java/Python result equality:',counts,'no model or action authority, original bytes retained')
