"""QA ONLY: exact synthetic direct lower HTTP and visual activity fail-stop. Never access external network."""
import os,sys,json
from pathlib import Path
from fixture076 import URLS
assert os.environ.get('BOB_DISPOSABLE_HISTORY')=='1' and sys.argv[1:]==['--test-only']
root=Path(__file__).resolve().parents[2];src=root/'bob-android/src/pl/localagent/ai'
# No public-search provider is authorized in this test, regardless of query.
p=src/'PublicSearchTransport071.java';s=p.read_text();start=s.index(' static String fetch(String scope,String input)throws Exception{');assert s.endswith('\n}\n')
p.write_text(s[:start]+''' static String fetch(String scope,String input)throws Exception{
  TurnCeiling071.require(TurnCeiling071.Effect.PUBLIC_READ);throw new IOException("QA holds unexpected search");
 }
}
''')
allowed='java.util.Arrays.asList('+','.join(json.dumps(u) for u in URLS)+').contains(address)'
p=src/'PublicWeb.java';s=p.read_text();needle='static Page readPage(String address,CaptureHtml070 capture)throws Exception{';assert s.count(needle)==1
addition='''
        TurnCeiling071.require(TurnCeiling071.Effect.PUBLIC_READ);
        if(sourceScopeNative076()){
            java.net.URI url=new java.net.URI(address);String path=validate(url);String host=url.getHost();checkCooldown(host);ResearchStop059.check();
            if(!('''+allowed+'''))throw new IOException("QA holds unexpected source");
            try(java.net.Socket raw=new java.net.Socket(java.net.Proxy.NO_PROXY)){
                raw.connect(new java.net.InetSocketAddress("127.0.0.1",18720),2000);raw.setSoTimeout(2000);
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
p.write_text(s.replace(needle,needle+addition).replace(needle,'private static boolean sourceScopeNative076(){return true;}\n    '+needle,1))
# No visual browser egress even if a faulty UI launches it. Preserve all upstream
# scope/owner checks; actual separate activity launch logged before any WebView.
p=src/'VisualBrowserActivity.java';s=p.read_text();needle='@Override public void onCreate(Bundle b){super.onCreate(b);';assert s.count(needle)==1
p.write_text(s.replace(needle,'private static boolean sourceScopeVisualQa076(){return true;}\n '+needle+'if(sourceScopeVisualQa076()){android.util.Log.e("BobSourceScopeQA","UNEXPECTED_VISUAL_ACTIVITY");finish();return;}'))
