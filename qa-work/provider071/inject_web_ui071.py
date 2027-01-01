"""QA only: retain exact prior browser/typed fixtures, route search through strict frame.
PublicSearch.java stays product exact; every allowed synthetic source body uses
PublicWeb.body and every typed query uses PublicSearchTransport071.read.
No connector fallback or real network permitted for these paths.
"""
from pathlib import Path
import sys,tempfile,subprocess,hashlib
root=Path(sys.argv[1]).resolve();src=root/'bob-android/src/pl/localagent/ai';web=src/'PublicWeb.java';search=src/'PublicSearch.java';transport=src/'PublicSearchTransport071.java';before=hashlib.sha256(search.read_bytes()).hexdigest()
subprocess.run([sys.executable,str(root/'qa-work/inject_browser_review071.py'),str(web)],check=True)
# The old fixture generator also prepares a PublicSearch.java stub; discard
# it entirely. Only its exact original synthetic typed BODY data is reused.
with tempfile.TemporaryDirectory() as td:
 temporary=Path(td)/'PublicSearch.java';temporary.write_bytes(search.read_bytes());subprocess.run([sys.executable,str(root/'qa-work/inject_review_typed071.py'),str(temporary),str(web)],check=True)
assert hashlib.sha256(search.read_bytes()).hexdigest()==before
s=web.read_text();needle='byte[] raw=html.getBytes(java.nio.charset.StandardCharsets.UTF_8);Page page=extractDocument(address,raw,"text/html");';assert s.count(needle)==2
s=s.replace(needle,'byte[] fixture=html.getBytes(java.nio.charset.StandardCharsets.UTF_8);java.util.Map<String,String> framing=new java.util.HashMap<>();framing.put("content-length",Integer.toString(fixture.length));byte[] raw=body(new java.io.ByteArrayInputStream(fixture),framing,CAP);Page page=extractDocument(address,raw,"text/html");')
needle='if(browserReviewQaReject071())throw new IOException("QA holds unexpected URL");';assert s.count(needle)==1;s=s.replace(needle,'if(browserReviewQaReject071()){android.util.Log.i("BobProvider071QA","UNEXPECTED-BODY "+address);throw new IOException("QA holds unexpected URL");}')
web.write_text(s)
s=transport.read_text();start=s.index(' static String fetch(String scope,String input)throws Exception{');assert s.endswith('\n}\n');transport.write_text(s[:start]+''' static String fetch(String scope,String input)throws Exception{
  TurnCeiling071.require(TurnCeiling071.Effect.PUBLIC_READ);Endpoint e=endpoint(scope,input);PublicWeb.checkCooldown(e.host);ResearchStop059.check();
  boolean good=e.scope.equals("general")&&e.query.equals("wymagania tavren dotyczace pamieci i wersji"),bad=e.scope.equals("general")&&e.query.equals("wymagania lumo dotyczace pamieci");
  if(!good&&!bad){android.util.Log.i("BobProvider071QA","UNEXPECTED-SEARCH "+e.scope);throw new IOException("QA rejects unexpected search");}
  android.util.Log.i("BobTyped071QA","SEARCH "+e.query);
  StringBuilder html=new StringBuilder();for(int i=1;i<=(good?5:1);i++){String url="https://"+(good?"tavren-"+i:"lumo-invalid")+".example.org/docs";html.append("<a class='result__a' href='").append(url).append("'>Dokumentacja ").append(i).append("</a><a class='result__snippet' href='").append(url).append("'>777 MiB fake snippet</a>");}
  byte[] body=html.toString().getBytes(StandardCharsets.UTF_8),header=("HTTP/1.1 200 OK\\r\\nContent-Type: text/html\\r\\nContent-Length: "+(body.length+(bad?10:0))+"\\r\\nConnection: close\\r\\n\\r\\n").getBytes(StandardCharsets.US_ASCII);ByteArrayOutputStream raw=new ByteArrayOutputStream();raw.write(header);raw.write(body);
  try{String result=new String(read(e,new ByteArrayInputStream(raw.toByteArray()),System.nanoTime()+25_000_000_000L),StandardCharsets.UTF_8);android.util.Log.i("BobProvider071QA","FRAME-COMPLETE "+e.query);return result;}catch(Exception failure){android.util.Log.i("BobProvider071QA","FRAME-HELD "+e.query);throw failure;}
 }
}
''')
