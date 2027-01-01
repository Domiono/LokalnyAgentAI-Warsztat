"""Disposable API35 test-only transport: actual HTTP loopback via adb reverse.
All parser, body framing, endpoint, user tools and owner logic remain production exact.
"""
from pathlib import Path
import sys,os
assert os.getenv('BOB_DISPOSABLE_HISTORY')=='1'
root=Path(sys.argv[1]);p=root/'bob-android/src/pl/localagent/ai/PublicSearchTransport071.java';s=p.read_text();start=s.index(' static String fetch(String scope,String input)throws Exception{');assert s.endswith('\n}\n');p.write_text(s[:start]+''' static String fetch(String scope,String input)throws Exception{
  TurnCeiling071.require(TurnCeiling071.Effect.PUBLIC_READ);Endpoint e=endpoint(scope,input);PublicWeb.checkCooldown(e.host);ResearchStop059.check();
  if(!e.scope.equals("general")||!e.query.equals("wymagania norvel dotyczace pamieci"))throw new IOException("QA holds unexpected provider/query");
  try(Socket raw=new Socket(Proxy.NO_PROXY)){
   raw.connect(new InetSocketAddress("127.0.0.1",18710),2000);raw.setSoTimeout(2000);
   raw.getOutputStream().write(("GET "+e.path+" HTTP/1.1\\r\\nHost: "+e.host+"\\r\\nConnection: close\\r\\n\\r\\n").getBytes(StandardCharsets.US_ASCII));raw.getOutputStream().flush();
   return new String(read(e,raw.getInputStream(),System.nanoTime()+5_000_000_000L),StandardCharsets.UTF_8);
  }
 }
}
''')
p=root/'bob-android/src/pl/localagent/ai/PublicWeb.java';s=p.read_text();needle='static Page readPage(String address,CaptureHtml070 capture)throws Exception{';assert s.count(needle)==1
addition='''
        TurnCeiling071.require(TurnCeiling071.Effect.PUBLIC_READ);
        if(discoveryQa071()){
            java.net.URI url=new java.net.URI(address);String path=validate(url);String host=url.getHost();checkCooldown(host);ResearchStop059.check();
            if(!address.equals("https://norvel-1.example.org/docs")&&!address.equals("https://norvel-2.example.org/docs"))throw new IOException("QA holds unexpected source");
            try(java.net.Socket raw=new java.net.Socket(java.net.Proxy.NO_PROXY)){
                raw.connect(new java.net.InetSocketAddress("127.0.0.1",18710),2000);raw.setSoTimeout(2000);
                raw.getOutputStream().write(("GET "+path+" HTTP/1.1\\r\\nHost: "+host+"\\r\\nConnection: close\\r\\n\\r\\n").getBytes(java.nio.charset.StandardCharsets.US_ASCII));raw.getOutputStream().flush();
                java.io.InputStream in=bounded(raw.getInputStream(),System.nanoTime()+5_000_000_000L);String status=PublicHttpHeaders.line(in,200);if(!status.startsWith("HTTP/1.0 200 ")&&!status.startsWith("HTTP/1.1 200 "))throw new IOException("QA invalid response");
                java.util.Map<String,String> framing=PublicHttpHeaders.read(in);String type=framing.getOrDefault("content-type", "");if(!type.equals("text/html")||!framing.containsKey("content-length"))throw new IOException("QA invalid framing");
                byte[] bytes=body(in,framing,CAP);Page page=extractDocument(address,bytes,type);if(capture!=null)capture.accept(address,bytes,type,page);return page;
            }
        }
'''
s=s.replace(needle,needle+addition).replace(needle,'private static boolean discoveryQa071(){return true;}\n    '+needle,1);p.write_text(s)
