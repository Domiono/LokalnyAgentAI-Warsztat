"""Independent actual JVM verification of the exact source parser, no SDK install."""
import argparse,sys,subprocess,zipfile,tempfile,json
from pathlib import Path
p=argparse.ArgumentParser();p.add_argument('--root',type=Path,required=True);a=p.parse_args();sys.path.insert(0,str(a.root.resolve(strict=True)/'bob-python'))
from chain_data073 import FILES,EXPECTED,NAME,BAD_NAME,sha
from docx_source069 import SOURCE,SOURCE_SHA
assert (a.root/'bob-android/assets/docx-viewer069.zip').read_bytes()==SOURCE and sha(SOURCE)==SOURCE_SHA
with tempfile.TemporaryDirectory(prefix='docx-chain-jvm073-') as td:
 p=Path(td);src=p/'DocxReader.java'
 with zipfile.ZipFile(a.root/'bob-android/assets/docx-viewer069.zip') as z:src.write_bytes(z.read('src/pl/bob/docxviewer/DocxReader.java'))
 h=p/'Check.java';h.write_text('import pl.bob.docxviewer.DocxReader; import java.io.*; public class Check { public static void main(String[] args) throws Exception { try{String t=DocxReader.extract(new File(args[0]));System.out.write(t.getBytes(java.nio.charset.StandardCharsets.UTF_8));}catch(Exception e){System.exit(7);} }}',encoding='utf-8');subprocess.run(['java','-m','jdk.compiler/com.sun.tools.javac.Main','-encoding','UTF-8','-d',str(p),str(src),str(h)],check=True,timeout=60)
 for n,raw in FILES.items():(p/n).write_bytes(raw)
 x=subprocess.run(['java','-cp',str(p),'Check',str(p/NAME)],capture_output=True,check=True,timeout=15);assert x.stdout==EXPECTED.encode();bad=subprocess.run(['java','-cp',str(p),'Check',str(p/BAD_NAME)],capture_output=True,timeout=15);assert bad.returncode==7 and bad.stdout==b'';assert all((p/n).read_bytes()==raw for n,raw in FILES.items());print(json.dumps({'status':'PASS_EXACT_JVM_READER_UNSEEN','expected':EXPECTED,'actual':x.stdout.decode(),'bad_returncode':bad.returncode,'original_hashes':{n:sha(raw) for n,raw in FILES.items()},'native_ui':False},ensure_ascii=False))
