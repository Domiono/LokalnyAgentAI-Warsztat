import os,sys,json,hashlib,tempfile,io,zipfile
from pathlib import Path
p=Path(__file__).resolve().parent
root_source=p.parents[2]
sys.path.insert(0,str(root_source/'bob-python'))
from agent import Workspace,Memory
from gui import State,PhotoOnlyModel
import app_intent069 as intent,docx_program069 as doc
from capability_literal073 import transposed,resolve
sha=lambda b:hashlib.sha256(b).hexdigest()
locked=json.loads((p/'locked.json').read_text())
rows=[]
for x in locked:
 got=intent.classify(x['prompt']);assert got==x['expected'],x['id'];rows.append({'id':x['id'],'actual':got,'pass':True})
assert transposed('abcd',{'bacd','acbd'}) is None
assert transposed('docm',{'docx','docm'}) is None
assert transposed('cbaz',{'bcaz'})=='bcaz'
records=[]
with tempfile.TemporaryDirectory() as td:
 work=Path(td).resolve(strict=True);root=work/'project';root.mkdir();(root/'original.txt').write_bytes(b'preserve')
 os.environ['HOME']=str(work/'home')
 mem=Memory(':memory:');s=State(Workspace(root),mem,PhotoOnlyModel(),False)
 try:
  def send(q):return s.action('chat_send',{'text':q,'network_ceiling071':'local_only'})
  q=locked[0]['prompt'];r=send(q);a=s.chat.last_anchor()
  assert r['history'][-2]['content']==q and a['kind']=='docx_program069' and a['build_state']=='source_ready'
  mid=r['history'][-1]['app_archive069']['id'];raw=s.chat.download_app069(mid,False)
  assert raw==doc.source_archive()==(root_source/'bob-android/assets/docx-viewer069.zip').read_bytes() and doc.valid_archive(raw,a)
  records.append({'case':'exact_user_source','answer':r['answer'],'source_sha':sha(raw),'source_bytes':len(raw),'original_prompt_preserved':True,'anchor':a})
  # Explicit separate build, actual trusted local SDK, ephemeral test signer.
  assert doc.toolchain_status(), 'Local SDK/JDK unavailable; do not claim APK'
  r=send('Przygotuj apk');a=s.chat.last_anchor()
  assert a['build_state']=='apk_ready',r['answer']
  mid=r['history'][-1]['app_archive069']['id'];built=s.chat.download_app069(mid,False);apk=s.chat.download_app069(mid,True)
  assert apk==doc.verified_apk(built,a)
  with zipfile.ZipFile(io.BytesIO(built)) as z:
   proof=json.loads(z.read('build-proof.json'))
  assert proof['signature_verified'] and proof['test_key_ephemeral'] and not proof['installed'] and not proof['device_tested']
  records.append({'case':'actual_explicit_local_build','answer':r['answer'],'apk_sha':sha(apk),'apk_bytes':len(apk),'proof':proof})
  # Save no APK artifact outside disposable scratch; only verified synthetic metadata.
  r=send('Zrób program do odczytu plików DOCM na Androida')
  assert s.chat.last_anchor()==intent.UNSUPPORTED and 'app_archive069' not in r['history'][-1]
  assert {x.name:x.read_bytes() for x in root.iterdir()}=={'original.txt':b'preserve'}
 finally:mem.db.close()
print(json.dumps({'locked_cases':len(rows),'rows':rows,'records':records,'model_used':False,'original_exact':True,'native_device_tested':False},ensure_ascii=False,indent=2))
