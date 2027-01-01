"""Disposable API35 test transport. Actual HTTP via adb reverse; only exact fixture URL allowed."""
from pathlib import Path
import sys,os
assert os.getenv('BOB_DISPOSABLE_HISTORY')=='1';root=Path(sys.argv[1]);p=root/'bob-android/src/pl/localagent/ai/PublicSearchTransport071.java';s=p.read_text();start=s.index(' static String fetch(String scope,String input)throws Exception{');assert s.endswith('\n}\n');p.write_text(s[:start]+''' static String fetch(String scope,String input)throws Exception{
  TurnCeiling071.require(TurnCeiling071.Effect.PUBLIC_READ);throw new IOException("QA holds all provider searches for this exact source revision fixture");
 }
}
''')
p=root/'bob-android/src/pl/localagent/ai/PublicWeb.java';s=p.read_text();needle='static Page readPage(String address,CaptureHtml070 capture)throws Exception{';assert s.count(needle)==1
addition='''
        TurnCeiling071.require(TurnCeiling071.Effect.PUBLIC_READ);
        if(revisionQa071()){
            java.net.URI url=new java.net.URI(address);String path=validate(url);String host=url.getHost();checkCooldown(host);ResearchStop059.check();
            if(!address.equals("https://talver.example.org/manual"))throw new IOException("QA holds unexpected source");
            try(java.net.Socket raw=new java.net.Socket(java.net.Proxy.NO_PROXY)){
                raw.connect(new java.net.InetSocketAddress("127.0.0.1",18711),2000);raw.setSoTimeout(2000);
                raw.getOutputStream().write(("GET "+path+" HTTP/1.1\\r\\nHost: "+host+"\\r\\nConnection: close\\r\\n\\r\\n").getBytes(java.nio.charset.StandardCharsets.US_ASCII));raw.getOutputStream().flush();
                java.io.InputStream in=bounded(raw.getInputStream(),System.nanoTime()+5_000_000_000L);String status=PublicHttpHeaders.line(in,200);if(!status.startsWith("HTTP/1.0 200 ")&&!status.startsWith("HTTP/1.1 200 "))throw new IOException("QA invalid response");
                java.util.Map<String,String> framing=PublicHttpHeaders.read(in);String type=framing.getOrDefault("content-type", "");if(!type.equals("text/html")||!framing.containsKey("content-length"))throw new IOException("QA invalid framing");
                byte[] bytes=body(in,framing,CAP);Page page=extractDocument(address,bytes,type);if(capture!=null)capture.accept(address,bytes,type,page);return page;
            }
        }
'''
s=s.replace(needle,needle+addition).replace(needle,'private static boolean revisionQa071(){return true;}\n    '+needle,1);p.write_text(s)
