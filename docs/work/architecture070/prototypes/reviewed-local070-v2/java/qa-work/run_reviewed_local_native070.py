"""Fresh actual Python/Java parity and authenticated preview tokens, synthetic file-backed."""
import io,json,os,pathlib,subprocess,tempfile,wave,struct,zlib
import agent,gui,goal_flow068 as goals,goal_contract068 as c
from auth070 import Auth
from reviewed_local070 import ReviewedLocal,DOMAIN
def png(w,h):
 def ch(t,d):return struct.pack('>I',len(d))+t+d+struct.pack('>I',zlib.crc32(t+d)&0xffffffff)
 return b'\x89PNG\r\n\x1a\n'+ch(b'IHDR',struct.pack('>IIBBBBB',w,h,8,2,0,0,0))+ch(b'IDAT',zlib.compress((b'\0'+b'\0'*(w*3))*h))+ch(b'IEND',b'')
def wav(channels,rate):
 b=io.BytesIO()
 with wave.open(b,'wb') as w:w.setparams((channels,2,rate,9,'NONE','not compressed'));w.writeframes(b'\0'*(channels*2*9))
 return b.getvalue()
def obs(id,path,tool,metric):return dict(id=id,path=path,tool=tool,metric=metric)
def literal(id,op,*v):return dict(lhs=id,relation=op,rhs={'literal':list(v)})
def relation(id,op,r):return dict(lhs=id,relation=op,rhs={'observation':r})
def rows(mode,obs,criteria=()):return dict(outcome=mode,observations=obs,criteria=list(criteria))
with tempfile.TemporaryDirectory() as d:
 p=pathlib.Path(d);root=p/'sample';root.mkdir();(root/'Pomiary').mkdir()
 original={'Pomiary/Próbka Łódź.WAV':wav(1,16000),'Ustawienia.json':b'{"x":{"a":1,"a":2},"y":3,"y":4}', 'Zestaw.csv':b'Dzial;Rok;Sztuki\nA;2026;8\nB;2026;3\nC;2026;7\n','Podgląd.png':png(211,109),'Wersja B.png':png(250,110)}
 for n,b in original.items():(root/n).write_bytes(b)
 state=gui.State(agent.Workspace(root),agent.Memory(':memory:'),gui.PhotoOnlyModel(),network=False);pilot=ReviewedLocal(state,bytes(32))
 project=state.chat.project_key()
 tests=[
 ('fresh two metric Unicode WAV','Zbadaj próbkę audio według moich dwóch wymagań.',[next(iter(original))],rows('compare',[obs('hz',next(iter(original)),'wav','Hz'),obs('channels',next(iter(original)),'wav','kanały')],[literal('hz','=',16000),literal('channels','=',1)])),
 ('fresh JSON and CSV','Porównaj stan konfiguracji i zestawienia.', ['Ustawienia.json','Zestaw.csv'],rows('compare',[obs('duplicate','Ustawienia.json','json','powtórzone klucze'),obs('records','Zestaw.csv','csvstructure','rekordy')],[literal('duplicate','=',0),literal('records','>=',3)])),
 ('fresh observation RHS','Sprawdź czy drugi obraz nie jest mniejszy od pierwszego.', ['Podgląd.png','Wersja B.png'],rows('compare',[obs('a','Podgląd.png','png','wymiary'),obs('b','Wersja B.png','png','wymiary')],[relation('b','>=','a')])),
 ('fresh observe only','Podaj rozmiar tabeli w wierszach i kolumnach.', ['Zestaw.csv'],rows('observe',[obs('columns','Zestaw.csv','csvstructure','kolumny'),obs('records','Zestaw.csv','csvstructure','rekordy')]))]
 cases=[]
 try:
  for name,goal,selected,r in tests:
   spec={'goal_sha':goals.sha(goal),'project':project,**r}
   prev=pilot.preview(goal,selected,r,spec,explicit_host_review=True)
   result=pilot.select(prev['token'],goal,explicit_host_confirmation=True)
   assert result['status']=='verified',(name,result)
   cases.append(dict(name=name,goal=goal,selected=selected,rows=r,spec=spec,plan=prev['plan'],expected=result))
 finally:state.m.db.close()
 vector=p/'vectors.json';vector.write_text(c.canonical({'project':project,'cases':cases}),encoding='utf-8')
 env=os.environ.copy();cp=env['BOB_REVIEWED_NATIVE_CP']
 proc=subprocess.run(['java','-cp',cp,'pl.localagent.ai.TestReviewedLocal070',str(root),str(vector)],capture_output=True,text=True,timeout=60)
 assert proc.returncode==0,(proc.stdout,proc.stderr)
 lines=proc.stdout.splitlines();tokens=json.loads(next(l[7:] for l in lines if l.startswith('TOKENS ')));assert len(tokens)==len(cases)
 for t,v in zip(tokens,cases):
  auth=Auth(bytes(32),DOMAIN);row=auth.open(t);assert auth.seal(row)==t and row['spec']==v['spec'] and row['selected']==v['selected']
 for l in lines:
  if not l.startswith('TOKENS '):print(l)
 assert {x.relative_to(root).as_posix():x.read_bytes() for x in root.rglob('*') if x.is_file()}==original
 print('PASS cross-runtime authenticated preview canonical parity, exact original synthetic source bytes')
