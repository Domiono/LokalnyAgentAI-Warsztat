"""QA ONLY: replace lower socket transport for known exact synthetic URLs. Never execute external network."""
import os,sys,json
from pathlib import Path
assert os.environ.get('BOB_DISPOSABLE_HISTORY')=='1' and sys.argv[1:]==['--test-only']
root=Path(__file__).resolve().parents[2];src=root/'bob-android/src/pl/localagent/ai';cases=json.loads(Path(__file__).with_name('cases.json').read_text())
# Exact fixed provider scope and queries, real HTTP via adb reverse.
q='Arrays.asList('+','.join(json.dumps(c['query'],ensure_ascii=False) for c in cases)+').contains(e.query)'
allowed='java.util.Arrays.asList('+','.join(json.dumps('https://'+h+'/'+c['id']) for c in cases for h in ('refresh-a.example.org','refresh-b.example.com','refresh-c.example.net'))+').contains(address)'
p=src/'PublicSearchTransport071.java';s=p.read_text();start=s.index(' static String fetch(String scope,String input)throws Exception{');assert s.endswith('\n}\n')
p.write_text(s[:start]+''' static String fetch(String scope,String input)throws Exception{
  TurnCeiling071.require(TurnCeiling071.Effect.PUBLIC_READ);Endpoint e=endpoint(scope,input);PublicWeb.checkCooldown(e.host);ResearchStop059.check();
  if(!e.scope.equals("general")||!('''+q+'''))throw new IOException("QA holds unexpected search");
  try(Socket raw=new Socket(Proxy.NO_PROXY)){
   raw.connect(new InetSocketAddress("127.0.0.1",18718),2000);raw.setSoTimeout(2000);
   raw.getOutputStream().write(("GET "+e.path+" HTTP/1.1\\r\\nHost: "+e.host+"\\r\\nConnection: close\\r\\n\\r\\n").getBytes(StandardCharsets.US_ASCII));raw.getOutputStream().flush();
   return new String(read(e,raw.getInputStream(),System.nanoTime()+5_000_000_000L),StandardCharsets.UTF_8);
  }
 }
}
''')
p=src/'PublicWeb.java';s=p.read_text();needle='static Page readPage(String address,CaptureHtml070 capture)throws Exception{';assert s.count(needle)==1
addition='''
        TurnCeiling071.require(TurnCeiling071.Effect.PUBLIC_READ);
        if(combinedResearchFixture076()){
            java.net.URI url=new java.net.URI(address);String path=validate(url);String host=url.getHost();checkCooldown(host);ResearchStop059.check();
            if(!('''+allowed+'''))throw new IOException("QA holds unexpected source");
            try(java.net.Socket raw=new java.net.Socket(java.net.Proxy.NO_PROXY)){
                raw.connect(new java.net.InetSocketAddress("127.0.0.1",18718),2000);raw.setSoTimeout(2000);
                raw.getOutputStream().write(("GET "+path+" HTTP/1.1\\r\\nHost: "+host+"\\r\\nConnection: close\\r\\n\\r\\n").getBytes(java.nio.charset.StandardCharsets.US_ASCII));raw.getOutputStream().flush();
                java.io.InputStream in=bounded(raw.getInputStream(),System.nanoTime()+5_000_000_000L);String status=PublicHttpHeaders.line(in,200);
                if(!status.startsWith("HTTP/1.0 200 ")&&!status.startsWith("HTTP/1.1 200 "))throw new IOException("QA invalid response");
                java.util.Map<String,String> framing=PublicHttpHeaders.read(in);String type=framing.getOrDefault("content-type","");
                if(!type.equals("text/html")||!framing.containsKey("content-length"))throw new IOException("QA invalid framing");
                byte[] bytes=body(in,framing,CAP);Page page=extractDocument(address,bytes,type);
                if(capture!=null)capture.accept(address,bytes,type,page);return page;
            }
        }
'''
p.write_text(s.replace(needle,needle+addition).replace(needle,'private static boolean combinedResearchFixture076(){return true;}\n    '+needle,1))
