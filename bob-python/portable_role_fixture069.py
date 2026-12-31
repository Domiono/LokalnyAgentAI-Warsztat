"""Cross-runtime recipe transfer uses actual source/destination verification, only synthetic fixtures."""
import tempfile,re,hashlib
from pathlib import Path
import gui
from agent import Workspace,Memory
from paired_reuse_fixture069 import FILES,MUTATION,HASH_BYTES
SOURCE={n:FILES[n] for n in ('Logo.png','Ustawienia.json','ModelA.glb')}
DEST={n:FILES[n] for n in ('Nowa.png','Inne.json','ModelB.glb')}
SOURCE_Q='Podaj skrot kryptograficzny Logo.png, liczbe powtorzonych kluczy Ustawienia.json oraz wymiary siatki ModelA.glb.'
LEARN='Zapamietaj ten sposob jako Kontrola integralnosci'
EXPORT='Pokaz kod sposobu Kontrola integralnosci'
CODE='B69-PNG-HASH+JSON-JSON+GLB-GLB'
def extract(answer):
 m=re.search(r'^Kod sposobu: (B69-[A-Z0-9+\-]+)$',answer,re.M);assert m and m[1]==CODE,answer
 assert 'Logo.png' not in answer and 'Ustawienia.json' not in answer and 'ModelA.glb' not in answer
 return m[1]
def ask(code):return 'Sprawdz kod sposobu '+code+': Nowa.png i Inne.json i ModelB.glb'
def send(state,q):return state.action('chat_send',{'text':q})['answer']
def python_export():
 with tempfile.TemporaryDirectory() as td:
  d=Path(td)
  for n,b in SOURCE.items():(d/n).write_bytes(b)
  m=Memory(':memory:');s=gui.State(Workspace(d),m,object())
  try:
   assert '3/3 ma odczyt' in send(s,SOURCE_Q)
   assert 'Zapamiętałem nazwany sposób' in send(s,LEARN)
   return extract(send(s,EXPORT))
  finally:m.db.close()
def python_import(code):
 with tempfile.TemporaryDirectory() as td:
  d=Path(td)
  for n,b in DEST.items():(d/n).write_bytes(b)
  m=Memory(':memory:');s=gui.State(Workspace(d),m,object())
  try:
   assert 'Kod sposobu nie jest dowodem' in send(s,ask(code))
   assert 'nie mam takiego' in send(s,EXPORT).lower()
   assert 'Kod sposobu nie jest dowodem' in send(s,ask(code))
   (d/'Nowa.png').write_bytes(HASH_BYTES);(d/'Inne.json').write_bytes(MUTATION)
   ans=send(s,'Tak, sprawdz');assert '3/3 ma odczyt' in ans and hashlib.sha256(HASH_BYTES).hexdigest() in ans and 'Powtórzone klucze w tych samych obiektach JSON: 3' in ans
   assert 'Zapamiętałem nazwany sposób' in send(s,LEARN)
   return extract(send(s,EXPORT))
  finally:m.db.close()
