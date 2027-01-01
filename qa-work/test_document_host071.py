"""Actual JVM/controller/source parity and generated runtime. Synthetic only, no Android Keystore/device claim."""
import os,sys,subprocess,tempfile,zipfile,io,json,base64
from pathlib import Path
from xml.sax.saxutils import escape
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'bob-python'))
from document_form071 import manual
from document_graph070 import canonical,source_archive,source_goal
from flow_program_fixture070 import TRIP
def docx(rows):
    xml=('<w:document xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main"><w:body>'+''.join('<w:p><w:r><w:t>'+escape(x)+'</w:t></w:r></w:p>' for x in rows)+'</w:body></w:document>').encode()
    b=io.BytesIO()
    with zipfile.ZipFile(b,'w',zipfile.ZIP_DEFLATED) as z:
        z.writestr('[Content_Types].xml',b'<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types"><Override PartName="/word/document.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.document.main+xml"/></Types>')
        z.writestr('_rels/.rels',b'<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships"><Relationship Id="r1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/officeDocument" Target="word/document.xml"/></Relationships>')
        z.writestr('word/document.xml',xml)
    return b.getvalue()
def main():
    sdk=Path(os.environ['ANDROID_HOME']);jar=Path(os.environ['BOB_DOC_TEST_JSON_JAR']).resolve(strict=True)
    j=Path(os.environ['JAVA_HOME'])/'bin'/('java.exe' if os.name=='nt' else 'java') if os.environ.get('JAVA_HOME') else 'java'
    a=ROOT/'bob-android';qa=ROOT/'qa-work';android=sdk/'platforms/android-35/android.jar';cp=os.pathsep.join(map(str,(android,a/'vendor/jsoup-1.24.1.jar')))
    with tempfile.TemporaryDirectory() as d:
        w=Path(d).resolve();classes=w/'classes';classes.mkdir();form=qa/'document-host-form071.json';goal=manual(json.loads(form.read_text(encoding='utf-8')))
        (w/'goal.json').write_bytes(canonical(goal));(w/'numeric.json').write_bytes(canonical(TRIP))
        # Java argfile quoting supports Windows paths and avoids command length limits.
        sources=[*sorted((a/'src').rglob('*.java')),qa/'DocumentProgramHostProbe071.java',qa/'ProgramPilotProbe070.java']
        args=w/'compile.args';args.write_text('\n'.join('"'+p.as_posix().replace('"','\\"')+'"' for p in sources),encoding='utf-8')
        subprocess.run([str(j),'-m','jdk.compiler/com.sun.tools.javac.Main','-source','8','-target','8','-encoding','UTF-8','-cp',cp,'-d',str(classes),'@'+str(args)],check=True,timeout=240)
        cp=os.pathsep.join(map(str,(classes,jar,android)));assets=a/'assets'
        subprocess.run([str(j),'-cp',cp,'pl.localagent.ai.ProgramPilotProbe070',str(assets/'flow-program-template070.zip'),str(w/'numeric.json')],check=True,timeout=30)
        raw=w/'java.zip'
        subprocess.run([str(j),'-cp',cp,'pl.localagent.ai.DocumentProgramHostProbe071',str(assets/'document-flow-template070.zip'),str(assets/'flow-program-template070.zip'),str(form),str(w/'goal.json'),str(raw)],check=True,timeout=30)
        assert source_goal(raw.read_bytes())==goal
        src=w/'runtime';src.mkdir()
        with zipfile.ZipFile(raw) as z,zipfile.ZipFile(io.BytesIO(source_archive(goal))) as py:
            assert set(z.namelist())==set(py.namelist())
            for n in z.namelist():
                assert z.read(n)==py.read(n)
                f=src/n;f.parent.mkdir(parents=True,exist_ok=True);f.write_bytes(z.read(n))
        print('PASS exact member parity and Python source validation for Java generated fresh goal',flush=True)
        probe=w/'DocumentFlowProbe.java';probe.write_bytes((qa/'DocumentFlowHostRuntime071.java.source').read_bytes());runtime=w/'runtime-classes';runtime.mkdir()
        subprocess.run([str(j),'-m','jdk.compiler/com.sun.tools.javac.Main','-source','8','-target','8','-encoding','UTF-8','-cp',os.pathsep.join(map(str,(android,jar))),'-d',str(runtime),*map(str,sorted((src/'src').rglob('*.java'))),str(probe)],check=True,timeout=60)
        doc=w/'notes.docx';csv=w/'stock.csv'
        doc.write_bytes(docx(['Dostawa','BRAK: zawór','brak: przewód','W magazynie']))
        csv.write_bytes('Towar;Status;Ilość\nWąż;Niski;1\nPompa;Wysoki;8\n"=1+2";Niski;"+3"\n'.encode())
        before=(doc.read_bytes(),csv.read_bytes())
        out=subprocess.run([str(j),'-Dstdout.encoding=windows-1252','-cp',os.pathsep.join(map(str,(runtime,jar))),'pl.localagent.ai.DocumentFlowProbe',str(src/'assets/goal.json'),'f1',str(doc),'f2',str(csv)],capture_output=True,check=True,timeout=15)
        r=json.loads(out.stdout)
        assert [x['preview'] for x in r]==['BRAK: zawór\nbrak: przewód','2','Towar | Ilość\nWąż | 1\n=1+2 | +3\n'],r
        assert base64.b64decode(r[0]['export'])=='BRAK: zawór\nbrak: przewód'.encode()
        assert base64.b64decode(r[2]['export'])=='"Towar","Ilość"\r\n"Wąż","1"\r\n"\'=1+2","\'+3"\r\n'.encode()
        assert (doc.read_bytes(),csv.read_bytes())==before
        print('PASS reviewed Java source runtime DOCX+CSV exact filtered/count/projected outputs including formula guard, original bytes unchanged',flush=True)
if __name__=='__main__':main()
