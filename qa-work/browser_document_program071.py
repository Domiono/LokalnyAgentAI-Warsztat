"""Actual optional Bob browser form -> authenticated reviewed artifact -> SDK/JVM."""
import os,sys,io,json,hashlib,zipfile,tempfile,subprocess,base64,sqlite3
from pathlib import Path
from playwright.sync_api import sync_playwright,expect
from browser_program_pilot070 import server,stop,api
import document_graph070 as graph
import document_program070 as doc
import program_backend071 as backend
CT=b'<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types"><Override PartName="/word/document.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.document.main+xml"/></Types>'
REL=b'<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships"><Relationship Id="r1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/officeDocument" Target="word/document.xml"/></Relationships>'
def docx(rows):
 from xml.sax.saxutils import escape
 xml=('<w:document xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main"><w:body>'+''.join('<w:p><w:r><w:t>'+escape(x)+'</w:t></w:r></w:p>' for x in rows)+'</w:body></w:document>').encode()
 b=io.BytesIO()
 with zipfile.ZipFile(b,'w',zipfile.ZIP_DEFLATED) as z:
  z.writestr('[Content_Types].xml',CT);z.writestr('_rels/.rels',REL);z.writestr('word/document.xml',xml)
 return b.getvalue()
def actual_runtime(work,source,goal):
 # Exact independently validated generated program archive, never execute a user's code.
 assert graph.source_goal(source)==goal
 src=work/'validated-source';src.mkdir()
 with zipfile.ZipFile(io.BytesIO(source)) as z:
  assert set(z.namelist())==doc.NAMES
  for n in z.namelist():
   p=src/n;p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(z.read(n))
 classes=work/'classes';classes.mkdir();probe=work/'DocumentFlowProbe.java'
 probe.write_bytes((Path(__file__).parent/'DocumentFlowProbe071.java.source').read_bytes())
 java=os.environ.get('JAVA_HOME');java=str(Path(java)/'bin'/('java.exe' if os.name=='nt' else 'java')) if java else 'java'
 sdk=Path(os.environ['ANDROID_HOME']);j=Path(os.environ['BOB_DOC_TEST_JSON_JAR'])
 subprocess.run([java,'-m','jdk.compiler/com.sun.tools.javac.Main','-source','8','-target','8','-encoding','UTF-8','-cp',os.pathsep.join(map(str,(sdk/'platforms/android-35/android.jar',j))),'-d',str(classes),*map(str,sorted((src/'src').rglob('*.java'))),str(probe)],check=True)
 input1=work/'inspection.docx';input2=work/'inventory.csv'
 input1.write_bytes(docx(['Sprawne','PILNE: zawór','pilne: złącze','Zapas','Pilne: osłona']))
 input2.write_bytes('Sprzęt;Stan;Wartość\nWąż;Oddany;30\nPompa;Wydany;80\n"=3+3";Oddany;"+17"\n'.encode())
 before=[p.read_bytes() for p in (input1,input2)]
 proc=subprocess.run([java,'-Dstdout.encoding=windows-1252','-cp',os.pathsep.join(map(str,(classes,j))),'pl.localagent.ai.DocumentFlowProbe',str(src/'assets/goal.json'),'f1',str(input1),'f2',str(input2)],capture_output=True,check=True,timeout=10)
 rows=json.loads(proc.stdout)
 assert [r['preview'] for r in rows]==['PILNE: zawór\npilne: złącze','3','Sprzęt | Wartość\nWąż | 30\n=3+3 | +17\n','2'],rows
 assert base64.b64decode(rows[0]['export'])=='PILNE: zawór\npilne: złącze'.encode()
 assert base64.b64decode(rows[2]['export'])=='"Sprzęt","Wartość"\r\n"Wąż","30"\r\n"\'=3+3","\'+17"\r\n'.encode()
 assert [p.read_bytes() for p in (input1,input2)]==before
 print('PASS actual fresh reviewed source Java runtime: DOCX 2 shown/3 counted, CSV 2 exact filtered/projected/formula-neutralized export; original bytes unchanged',flush=True)
def main():
 native='--native-dpapi' in sys.argv
 if native:assert sys.platform=='win32'
 with tempfile.TemporaryDirectory() as d,sync_playwright() as pw:
  work=Path(d).resolve();project=work/'project';project.mkdir();(project/'original.txt').write_bytes(b'untouched')
  db=work/'memory.db';key=os.urandom(32)
  opt={'headless':True}
  if os.environ.get('BOB_PILOT070_CHROMIUM'):opt['executable_path']=os.environ['BOB_PILOT070_CHROMIUM']
  browser=pw.chromium.launch(**opt)
  p,url=server(project,db,key,native)
  try:
   assert api(url,'pilot070_program_status',{},False)[0]==403
   page=browser.new_page(accept_downloads=True);errors=[];page.on('pageerror',lambda e:errors.append(str(e)));page.goto(url)
   def response(suffix):return lambda r:r.request.method=='POST' and r.url.endswith('/api/pilot070_program_'+suffix)
   with page.expect_response(response('status')) as rr:page.locator('#pg070 > summary').click()
   assert rr.value.json()=={'enabled':False,'saved':[]}
   with page.expect_response(response('enable')) as rr:page.locator('#pg-enable').click()
   assert rr.value.json()=={'enabled':True,'saved':[]}
   expect(page.locator('#pg-controls')).to_be_visible()
   page.locator('#pg-goal').fill('Z protokołu wypisz pierwsze pilne usterki i policz wszystkie; z tabeli pokaż oddany sprzęt i wartość.')
   page.locator('#pg-doc-toggle').click();expect(page.locator('#pg-doc-form')).to_be_visible()
   page.locator('#pg-doc-title').fill('Odbiór serwisowy')
   page.get_by_role('textbox',name='Nazwa dokumentu 1',exact=True).fill('Protokół')
   page.get_by_label('Format dokumentu 1',exact=True).select_option('docx')
   page.locator('#pg-doc-add').click();page.get_by_role('textbox',name='Nazwa dokumentu 2',exact=True).fill('Tabela')
   page.get_by_label('Format dokumentu 2',exact=True).select_option('csv')
   page.get_by_label('Separator CSV 2',exact=True).select_option('semicolon')
   def step(i,op,source):
    page.locator('#pg-doc-op').click();page.get_by_label('Działanie dokumentu '+str(i),exact=True).select_option(op);page.get_by_label('Źródło kroku '+str(i),exact=True).select_option(source)
   step(1,'lines','f1')
   step(2,'filter_lines','r1');page.get_by_label('Szukany tekst 2',exact=True).fill('pilne');page.get_by_label('Dopasowanie 2',exact=True).select_option('contains')
   step(3,'take','r2');page.get_by_label('Liczba pozycji 3',exact=True).fill('2')
   step(4,'count','r2')
   step(5,'where','f2');page.get_by_label('Kolumna filtra 5',exact=True).fill('Stan');page.get_by_label('Szukany tekst 5',exact=True).fill('Oddany');page.get_by_label('Dopasowanie 5',exact=True).select_option('equals');page.get_by_label('Rozróżniaj wielkość liter 5',exact=True).check()
   step(6,'columns','r5');page.get_by_label('Kolumny wyboru 6 (jedna w wierszu)',exact=True).fill('Sprzęt\nWartość')
   step(7,'count','r5')
   for i,(ref,label,export) in enumerate([('r3','Pierwsze pilne','txt'),('r4','Wszystkie pilne','none'),('r6','Oddane','csv'),('r7','Liczba oddanych','none')],1):
    page.locator('#pg-doc-output').click();page.get_by_label('Nazwa wyniku dokumentów '+str(i),exact=True).fill(label);page.get_by_label('Źródło wyniku dokumentów '+str(i),exact=True).select_option(ref);page.get_by_label('Zapis wyniku dokumentów '+str(i),exact=True).select_option(export)
   with page.expect_response(response('manual')) as rr:page.locator('#pg-doc-manual').click()
   advisory=rr.value.json();assert advisory['status']=='advisory_only'
   expect(page.locator('#pg-preview')).to_contain_text('Wybierz kolumny „Sprzęt”, „Wartość”')
   expect(page.locator('#pg-preview')).to_contain_text('osobny zapis CSV')
   page.get_by_label('Nazwa wyniku dokumentów 4',exact=True).fill('Liczba oddanych zmiana');expect(page.locator('#pg-select')).to_be_hidden()
   page.get_by_label('Nazwa wyniku dokumentów 4',exact=True).fill('Liczba oddanych')
   with page.expect_response(response('manual')) as rr:page.locator('#pg-doc-manual').click()
   advisory=rr.value.json();assert advisory['status']=='advisory_only'
   expect(page.locator('#pg-select')).to_be_visible()
   assert json.loads(api(url,'pilot070_program_status',{})[1])['saved']==[]
   # Invalid structured operation and explicit credential-like literal cannot
   # replace the accepted pending plan; no new model route or arbitrary code.
   bad={'profile':'documents','title':'X','inputs':[{'label':'Tabela','format':'csv','separator':'semicolon'}],'operations':[{'op':'exec','input':'f1'}],'outputs':[{'ref':'f1','label':'Pokaż','export':'none'}]}
   assert api(url,'pilot070_program_manual',{'objective':'Test','form':bad})[0]!=200
   bad['operations']=[{'op':'where','input':'f1','column':'Stan','literal':'password=secret','match':'equals','case_sensitive':True}];bad['outputs']=[{'ref':'r1','label':'Pokaż','export':'none'}]
   assert api(url,'pilot070_program_manual',{'objective':'Test','form':bad})[0]!=200
   with page.expect_response(response('select')) as rr:page.locator('#pg-select').click()
   review=rr.value.json();assert review['saved'] is False and review['executed'] is False and review['status']=='awaiting_approval'
   assert json.loads(api(url,'pilot070_program_status',{})[1])['saved']==[]
   assert api(url,'pilot070_program_keep',{'token':review['token'],'source_sha':'0'*64,'confirmation':False})[0]!=200
   with page.expect_response(response('keep')) as rr:page.locator('#pg-keep').click()
   kept=rr.value.json();assert kept['status']=='source_ready' and kept['project_written'] is False and kept['executed'] is False
   mid=kept['id'];assert kept['anchor']['kind']=='document_flow070'
   expect(page.locator('#pg-status')).to_have_text('Źródła zachowane.')
   code,source=api(url,'pilot070_program_download',{'id':mid});assert code==200
   assert backend.valid_archive(source,kept['anchor']);goal=graph.source_goal(source);assert goal['title']=='Odbiór serwisowy'
   with page.expect_download() as downloaded:page.get_by_role('button',name='Pobierz źródła ZIP · '+str(mid),exact=True).click()
   assert Path(downloaded.value.path()).read_bytes()==source
   assert api(url,'chat_archive',{'id':mid})[0]!=200
   assert api(url,'pilot070_program_keep',{'token':review['token'],'source_sha':review['source_sha'],'confirmation':True})[0]!=200
   assert api(url,'pilot070_program_build',{'id':mid,'confirmation':False})[0]!=200
   code,built=api(url,'pilot070_program_build',{'id':mid,'confirmation':True});assert code==200,code
   verified=doc.inspect_built(built,source);assert verified and verified[1]['permissions']==[] and verified[1]['test_key_ephemeral'] and not verified[1]['installed']
   actual_runtime(work,source,goal)
   assert not errors,errors;page.close()
   print('PASS actual browser visual document form, human review, invalid/secret held, explicit keep/download, raw receipt, generic bypass holds and actual local SDK signed APK',flush=True)
  finally:stop(p);browser.close()
  # Restart with same authenticated host key; then wrong project and wrong key
  # must not expose the saved artifact or silently reactivate the pending plan.
  for root,k,expected,use_native in [(project,key,True,native),(project,os.urandom(32),False,False),(work/'other-project',key,False,native)]:
   root.mkdir(exist_ok=True)
   p,url=server(root,db,k,use_native)
   try:
    code,raw=api(url,'pilot070_program_download',{'id':mid})
    assert (code==200)==expected
    if expected:assert raw==source
   finally:stop(p)
  assert {x.name:x.read_bytes() for x in project.iterdir()}=={'original.txt':b'untouched'}
  print('PASS actual restart exact source receipt, wrong host key/project held; no project writes or install; native DPAPI '+str(native),flush=True)
if __name__=='__main__':main()
