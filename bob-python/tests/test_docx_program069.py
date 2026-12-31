"""Independent actual parser and artifact tests. No arbitrary project execution."""
import io,os,tempfile,unittest,zipfile,subprocess,shutil
from pathlib import Path
from unittest.mock import patch
import docx_program069 as d
import docx_viewer_fixture069 as f
class Docx(unittest.TestCase):
 def test_source_exact(self):
  raw=d.source_archive();self.assertEqual(d.digest(raw),d.SOURCE_SHA)
  with zipfile.ZipFile(io.BytesIO(raw)) as z:
   self.assertEqual(set(z.namelist()),d.NAMES)
   m=z.read("AndroidManifest.xml")
   self.assertNotIn(b"uses-permission",m)
   self.assertIn(b'android:allowBackup="false"',m)
   src=z.read('src/pl/bob/docxviewer/ViewerActivity.java')
   self.assertIn(b'Intent.ACTION_OPEN_DOCUMENT',src);self.assertNotIn(b'FLAG_GRANT_WRITE_URI_PERMISSION',src)
 def test_no_sdk_no_build(self):
  with patch.dict(os.environ,{"ANDROID_HOME":"","ANDROID_SDK_ROOT":""}):
   self.assertFalse(d.toolchain_status())
   with self.assertRaises(FileNotFoundError):d.build_archive()
 @unittest.skipUnless(shutil.which("java"),"Requires installed Java JDK")
 def test_actual_reader_jvm(self):
  with tempfile.TemporaryDirectory() as td:
   root=Path(td)
   with zipfile.ZipFile(io.BytesIO(d.source_archive())) as z:
    reader=root/"DocxReader.java";reader.write_bytes(z.read("src/pl/bob/docxviewer/DocxReader.java"))
   harness=root/"Check.java";harness.write_text('import pl.bob.docxviewer.DocxReader; import java.io.*; public class Check { public static void main(String[] args) throws Exception { try{String t=DocxReader.extract(new File(args[0]));System.out.write(t.getBytes(java.nio.charset.StandardCharsets.UTF_8));}catch(Exception e){System.exit(7);} }}',encoding="utf-8")
   subprocess.run(["java","-m","jdk.compiler/com.sun.tools.javac.Main","-d",td,str(reader),str(harness)],check=True,capture_output=True,timeout=60)
   for n,raw in f.FILES.items():
    path=root/n;path.write_bytes(raw)
    result=subprocess.run(["java","-cp",td,"Check",str(path)],capture_output=True,timeout=20)
    if n.startswith("01"):self.assertEqual(result.returncode,0);self.assertEqual(result.stdout.decode(),f.EXPECTED)
    else:self.assertEqual(result.returncode,7);self.assertEqual(result.stdout,b"")
    self.assertEqual(path.read_bytes(),raw)
 def test_build_archive_when_toolchain_explicit(self):
  if not d.toolchain_status():self.skipTest("No configured offline Android toolchain")
  raw=d.build_archive();apk=d.verified_apk(raw,d.anchor(raw,"apk_ready"))
  self.assertIsInstance(apk,bytes);self.assertIsNone(d.verified_apk(raw+b"x",d.anchor(raw,"apk_ready")))
