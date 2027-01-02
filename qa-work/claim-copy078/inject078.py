"""Replace only exact text transport on disposable QA source; no visual/model route."""
import os,sys,json
from pathlib import Path
import fixture078 as F
assert os.environ.get('BOB_DISPOSABLE_HISTORY')=='1' and sys.argv[1:]==['--test-only']
src=Path(__file__).resolve().parents[2]/'bob-android/src/pl/localagent/ai'
def lit(x):return json.dumps(x)
def allowed(xs,var):return 'java.util.Arrays.asList('+','.join(map(lit,xs))+').contains('+var+')'
p=src/'PublicSearchTransport071.java';s=p.read_text();i=s.index(' static String fetch(String scope,String input)throws Exception{');assert s.endswith('\n}\n')
p.write_text(s[:i]+''' static String fetch(String scope,String input)throws Exception{
  TurnCeiling071.require(TurnCeiling071.Effect.PUBLIC_READ);Endpoint e=endpoint(scope,input);PublicWeb.checkCooldown(e.host);ResearchStop059.check();
  if(!"general".equals(e.scope)||!('''+allowed(F.SEARCH,'e.query')+'''))throw new IOException("QA holds unexpected search");
  try(Socket raw=new Socket(Proxy.NO_PROXY)){
    raw.connect(new InetSocketAddress("127.0.0.1",'''+str(F.PORT)+'''),2000);raw.setSoTimeout(2000);
    raw.getOutputStream().write(("GET "+e.path+" HTTP/1.1\\r\\nHost: "+e.host+"\\r\\nConnection: close\\r\\n\\r\\n").getBytes(StandardCharsets.US_ASCII));raw.getOutputStream().flush();
    return new String(read(e,raw.getInputStream(),System.nanoTime()+5_000_000_000L),StandardCharsets.UTF_8);
  }
 }
}
''')
p=src/'PublicWeb.java';s=p.read_text();n='static Page readPage(String address,CaptureHtml070 capture)throws Exception{';assert s.count(n)==1
addition='''
        TurnCeiling071.require(TurnCeiling071.Effect.PUBLIC_READ);
        if(claimQa078()){
            URI url=new URI(address);String path=validate(url);String host=url.getHost();checkCooldown(host);ResearchStop059.check();
            if(!('''+allowed(F.PAGES,'address')+'''))throw new IOException("QA holds unexpected text source");
            try(Socket raw=new Socket(Proxy.NO_PROXY)){
                raw.connect(new InetSocketAddress("127.0.0.1",'''+str(F.PORT)+'''),2000);raw.setSoTimeout(2000);
                raw.getOutputStream().write(("GET "+path+" HTTP/1.1\\r\\nHost: "+host+"\\r\\nConnection: close\\r\\n\\r\\n").getBytes(StandardCharsets.US_ASCII));raw.getOutputStream().flush();
                InputStream in=bounded(raw.getInputStream(),System.nanoTime()+5_000_000_000L);String[] status=PublicHttpHeaders.line(in,200).split(" ",3);
                if(status.length!=3||!status[0].startsWith("HTTP/1."))throw new IOException("QA invalid response");
                Map<String,String> framing=PublicHttpHeaders.read(in);int code=Integer.parseInt(status[1]);
                if(code!=200)throw new HttpError(code);
                String type=framing.getOrDefault("content-type","");
                if(!"text/html".equals(mime(type))||!framing.containsKey("content-length"))throw new IOException("QA invalid framing");
                byte[] bytes=body(in,framing);Page page=extractDocument(address,bytes,type);
                if(capture!=null){ResearchStop059.check();capture.accept(address,bytes,type,page);}return page;
            }
        }
'''
p.write_text(s.replace(n,'private static boolean claimQa078(){return true;}\n    '+n+addition,1))
p=src/'PublicSearch.java';s=p.read_text()
n='return new JSONObject().put("query",q).put("links",rows).put("provider","Publiczne wyniki DuckDuckGo (HTML, bez logowania)");'
assert s.count(n)==1
q=next(c['input_claim'] for c in F.CASES if c.get('mask_scope'))
r='JSONObject qaResult='+n.removeprefix('return ').removesuffix(';')+';if('+lit(q)+'.equals(q))qaResult.put("scope","unknown").put("provider","Synthetic scope withheld");return qaResult;'
p.write_text(s.replace(n,r,1))
print("PASS exact synthetic lower text transport; unknown scope metadata removed only after actual general capture for locked Koral.")

