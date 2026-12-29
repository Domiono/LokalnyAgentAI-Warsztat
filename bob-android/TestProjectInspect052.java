package pl.localagent.ai;
import java.util.zip.CRC32;
import java.nio.*;
final class TestProjectInspect052{
 static void check(boolean b){if(!b)throw new AssertionError();}
 public static void main(String[] args)throws Exception{
  String src="import rootmod\nfrom .helper import f\nimport otherlib\n# import ignored\ndef f():\n    import nested\n";
  String res=PythonImports052.report(src,"sub/main.py",p->p.equals("rootmod.py")||p.equals("sub/helper.py"));
  check(res.contains("Jawne importy Python: 3; lokalne kandydaty 2; niepotwierdzone 1")&&!res.contains("nested"));
  String html="<link rel=\"stylesheet\" href=\"./style.css?v=2\"><img src=\"missing.png\"><script src=\"https://example.org/a.js\"></script><img src=\"data:image/png;base64,abc\"><img src=\"../token.txt\"><a href=\"ignore.html\">link</a><script>var x='<img src=ignore>';</script>";
  res=HtmlAssets052.report(html,"sub/index.html",p->p.equals("sub/style.css"));
  check(res.contains("Zasoby HTML: 5; lokalne istniejące 1; brak 1; zewnętrzne 1; osadzone 1; niepotwierdzone 1")&&!res.contains("token.txt")&&!res.contains("example.org"));
  ByteBuffer b=ByteBuffer.allocate(33);b.put(new byte[]{(byte)137,80,78,71,13,10,26,10,0,0,0,13,73,72,68,82});b.putInt(1024).putInt(512).put(new byte[]{8,6,0,0,0});CRC32 crc=new CRC32();crc.update(b.array(),12,17);b.putInt((int)crc.getValue());
  res=PngInfo052.report(b.array(),33);check(res.contains("1024 × 512")&&res.contains("2097152 B (2.00 MiB)"));
  b.array()[32]^=1;boolean held=false;try{PngInfo052.report(b.array(),33);}catch(java.io.IOException e){held=true;}check(held);
  System.out.println("PASS: Python candidate imports, local HTML assets external held, PNG header CRC and estimate.");
 }
}
