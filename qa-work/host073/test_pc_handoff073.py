"""Actual existing authenticated localhost flow, one standard user command, exact source and direct APK response. No native Windows/browser/phone claim."""
import argparse,os,sys,subprocess,tempfile,io,json,hashlib,urllib.request,urllib.parse,urllib.error,base64,socket,sqlite3,contextlib,zipfile
from pathlib import Path
p=argparse.ArgumentParser();p.add_argument('--root',type=Path,required=True);a=p.parse_args();root=a.root.resolve(strict=True);sys.path.insert(0,str(root/'bob-python'))
import docx_program069 as doc,docx_transfer069 as transfer
sha=lambda x:hashlib.sha256(x).hexdigest();cmd='Wczytaj ZIP czytnika DOCX z telefonu i przygotuj APK';assert '„'+cmd+'”' in transfer.TOP and transfer.request(cmd,None)=='import_build'
assert 'Jeśli komputer ma skonfigurowane Android SDK i JDK' in transfer.TOP and 'Pobierz APK czytnika' in transfer.TOP and 'sam zdecydujesz' in transfer.TOP
src=(root/'bob-android/assets/docx-viewer069.zip').read_bytes();assert src==doc.source_archive() and sha(src)==doc.SOURCE_SHA
assert doc.toolchain_status(),'Exact existing local SDK is required for positive arm'
records=[]
for sdk in (True,False):
 with tempfile.TemporaryDirectory(prefix='bob-pc-handoff073-') as td:
  d=Path(td).resolve(strict=True);project=d/'project';project.mkdir();sentinel=project/'original.txt';sentinel.write_bytes(b'preserve exact original');memory=d/'memory.sqlite'
  with socket.socket() as sock:sock.bind(('127.0.0.1',0));port=sock.getsockname()[1]
  env={**os.environ,'HOME':td,'USERPROFILE':td,'PYTHONDONTWRITEBYTECODE':'1'}
  if not sdk:
   for k in ('ANDROID_HOME','ANDROID_SDK_ROOT'):env.pop(k,None)
  proc=subprocess.Popen([sys.executable,'-c','import gui;gui.public_status=lambda:True;gui.main()','--project',str(project),'--port',str(port),'--memory',str(memory),'--no-browser','--photo-only'],cwd=root/'bob-python',stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True,env=env)
  try:
   url=proc.stdout.readline().strip().split('adres: ',1)[1];u=urllib.parse.urlsplit(url);base=f'{u.scheme}://{u.netloc}';assert u.hostname=='127.0.0.1'
   def call(action,data,auth=True):
    req=urllib.request.Request(base+'/api/'+action,data=json.dumps(data,ensure_ascii=False).encode(),headers={'Content-Type':'application/json','X-Agent-Token':u.fragment if auth else 'wrong'},method='POST')
    try:
     with urllib.request.urlopen(req,timeout=240) as r:return r.status,r.read()
    except urllib.error.HTTPError as e:return e.code,e.read()
   def send(q):
    code,body=call('chat_stream',{'text':q,'network_ceiling071':'local_only'});assert code==200
    return next(e['result'] for e in map(json.loads,body.splitlines()) if 'result' in e)
   def select(row,b,auth=True):
    body={'id':row['history'][-1]['docx_import069']['id'],'data':base64.b64encode(b).decode(),'turn_epoch068':row['chat_epoch068']};code,result=call('chat_docx_import069',body,auth);return code,json.loads(result)
   # Explicit build intent plus explicit exact source selection; no needless second chat turn.
   row=send(cmd);assert 'Wybierz zapisany ZIP czytnika' in row['answer'];assert select(row,src,False)[0]==403
   code,bad=select(row,src+b'CORRUPT');assert code==200 and 'Nie potwierdziłem identycznych' in bad['answer'] and 'app_archive069' not in bad['history'][-1]
   assert select(row,src)[0]==400
   code,result=select(bad,src);assert code==200
   row=result['history'][-1]['app_archive069'];ident=row['id'];assert call('chat_app_archive069',{'id':ident,'apk':True},False)[0]==403
   with contextlib.closing(sqlite3.connect(memory)) as db:anchor=json.loads(db.execute('SELECT detail FROM chat_anchors ORDER BY message_id DESC LIMIT 1').fetchone()[0])
   code,raw=call('chat_app_archive069',{'id':ident,'apk':False});assert code==200
   if sdk:
    assert row['state']=='apk_ready' and 'Pobierz APK czytnika' in result['answer'] and 'sam zdecydujesz' in result['answer']
    code,apk=call('chat_app_archive069',{'id':ident,'apk':True});assert code==200 and apk==doc.verified_apk(raw,anchor)
    with zipfile.ZipFile(io.BytesIO(raw)) as z:proof=json.loads(z.read('build-proof.json'));assert z.read('Bob-DOCX-source.zip')==src and z.read('Bob-DOCX.apk')==apk
    assert proof['signature_verified'] is proof['test_key_ephemeral'] is True and proof['installed'] is proof['device_tested'] is False and proof['permissions']==[] and proof['source_sha']==sha(src) and proof['apk_sha']==sha(apk)
    records.append({'sdk':True,'command':cmd,'state':row['state'],'answer':result['answer'],'source_sha':sha(src),'apk_sha':sha(apk),'apk_bytes':len(apk),'proof':proof,'unauthorized_held':True,'tamper_held':True,'stale_held':True,'direct_apk_download_response':True})
   else:
    assert row['state']=='source_ready' and raw==src and 'Źródła ZIP są gotowe' in result['answer']
    assert call('chat_app_archive069',{'id':ident,'apk':True})[0]!=200
    records.append({'sdk':False,'state':row['state'],'answer':result['answer'],'source_sha':sha(src),'apk_available':False,'unauthorized_held':True,'tamper_held':True,'stale_held':True})
   assert list(project.iterdir())==[sentinel] and sentinel.read_bytes()==b'preserve exact original';call('close',{});proc.communicate(timeout=20);assert proc.returncode==0
  finally:
   if proc.poll() is None:proc.terminate();proc.wait(timeout=10)
print(json.dumps({'status':'PASS_EXISTING_AUTHENTICATED_PC_HANDOFF','rows':records,'model_used':False,'remote_dispatch':False,'user_data':False,'native_windows_or_android_ui':False},ensure_ascii=False,indent=2))
