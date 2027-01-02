"""QA ONLY. Exact local transport substitution and passive native event observation."""
import os,sys,json,hashlib
from pathlib import Path
import fixture077 as F
assert os.environ.get('BOB_DISPOSABLE_HISTORY')=='1' and sys.argv[1:]==['--test-only']
root=Path(__file__).resolve().parents[2];src=root/'bob-android/src/pl/localagent/ai'
def once(s,n,r):
 assert s.count(n)==1,n
 return s.replace(n,r,1)
def require(p,h):assert hashlib.sha256(p.read_bytes()).hexdigest()==h,p.name
def literal(x):return json.dumps(x)
# No query provider authorized by this fixture.
p=src/'PublicSearchTransport071.java';s=p.read_text();i=s.index(' static String fetch(String scope,String input)throws Exception{');assert s.endswith('\n}\n')
p.write_text(s[:i]+''' static String fetch(String scope,String input)throws Exception{
  TurnCeiling071.require(TurnCeiling071.Effect.PUBLIC_READ);throw new IOException("QA holds unexpected search");
 }
}
''')
allowed='java.util.Arrays.asList('+','.join(map(literal,F.ALL_URLS))+').contains(address)'
p=src/'VisualWebFetch.java';s=p.read_text();i=s.index(' static Result get(String address,VisualWebPolicy.Budget budget,boolean page,String requiredHost)throws Exception {')
# Replace only the actual outbound method; retain exact policy, budget, body parser.
s=s[:i]+''' static Result get(String address,VisualWebPolicy.Budget budget,boolean page,String requiredHost)throws Exception {
  URI u=VisualWebPolicy.validate(address);ResearchStop059.check();budget.request();
  if(!('''+allowed+''')||requiredHost!=null&&!requiredHost.equalsIgnoreCase(u.getHost()))throw new IOException("QA holds unknown visual URL");
  String host=u.getHost(),path=u.getRawPath();
  try(Socket raw=new Socket(Proxy.NO_PROXY)){
   raw.connect(new InetSocketAddress("127.0.0.1",'''+str(F.PORT)+'''),2000);raw.setSoTimeout(2000);
   raw.getOutputStream().write(("GET "+path+" HTTP/1.1\\r\\nHost: "+host+"\\r\\nX-Bob-QA-Lane: visual\\r\\nConnection: close\\r\\n\\r\\n").getBytes(StandardCharsets.US_ASCII));raw.getOutputStream().flush();
   InputStream in=new BufferedInputStream(raw.getInputStream());String[] status=line(in,200).split(" ",3);
   if(status.length!=3||!status[0].startsWith("HTTP/1."))throw new IOException("QA invalid response");
   int code=Integer.parseInt(status[1]);Map<String,String> headers=PublicHttpHeaders.read(in);ResearchStop059.check();
   if(code!=200)throw new IOException("HTTP "+code+". Nie omijam ograniczeń strony.");
   String mime=headers.getOrDefault("content-type","");
   if(!VisualWebPolicy.allowedMime(mime)||(page&&!VisualWebPolicy.pageMime(mime)))throw new IOException("QA invalid MIME");
   return new Result(u.toString(),mime,body(in,headers,budget,RESOURCE_CAP));
  }
 }
}
'''
p.write_text(s)
# The legitimate Do Boba fresh text handoff gets a distinct body, proving
# it did not reuse the cached visual HTML. Exact reader parser/capture kept.
allowed_text='java.util.Arrays.asList('+','.join(map(literal,[F.A,F.B]))+').contains(address)'
p=src/'PublicWeb.java';s=p.read_text();n='static Page readPage(String address,CaptureHtml070 capture)throws Exception{'
addition='''
        TurnCeiling071.require(TurnCeiling071.Effect.PUBLIC_READ);
        if(visualHandoffQa077()){
            java.net.URI url=new java.net.URI(address);String path=validate(url);String host=url.getHost();checkCooldown(host);ResearchStop059.check();
            if(!('''+allowed_text+'''))throw new IOException("QA holds unexpected text source");
            try(java.net.Socket raw=new java.net.Socket(java.net.Proxy.NO_PROXY)){
                raw.connect(new java.net.InetSocketAddress("127.0.0.1",'''+str(F.PORT)+'''),2000);raw.setSoTimeout(2000);
                raw.getOutputStream().write(("GET "+path+" HTTP/1.1\\r\\nHost: "+host+"\\r\\nX-Bob-QA-Lane: text\\r\\nConnection: close\\r\\n\\r\\n").getBytes(java.nio.charset.StandardCharsets.US_ASCII));raw.getOutputStream().flush();
                java.io.InputStream in=bounded(raw.getInputStream(),System.nanoTime()+5_000_000_000L);String status=PublicHttpHeaders.line(in,200);
                if(!status.startsWith("HTTP/1.0 200 ")&&!status.startsWith("HTTP/1.1 200 "))throw new IOException("QA invalid response");
                java.util.Map<String,String> framing=PublicHttpHeaders.read(in);String type=framing.getOrDefault("content-type","");
                if(!type.equals("text/html")||!framing.containsKey("content-length"))throw new IOException("QA invalid framing");
                byte[] bytes=body(in,framing,CAP);Page page=extractDocument(address,bytes,type);
                if(capture!=null)capture.accept(address,bytes,type,page);return page;
            }
        }
'''
s=once(s,n,'private static boolean visualHandoffQa077(){return true;}\n    '+n+addition);p.write_text(s)
# Observe real native WebView lifecycle/callbacks. No callback invoked by QA.
p=src/'VisualBrowserActivity.java';require(p,'57ab7a04aa7d006fe64e054b031a084a82df1f1ba6c2d58b92a47b1c9e0c2e18');s=p.read_text()
n='private static boolean webViewConfigured=false;'
title_checks=''.join('if('+literal(t)+'.equals(title))return '+str(idx)+';' for t,idx in F.TITLE_CODES.items())
s=once(s,n,n+'''
 private static final java.util.concurrent.atomic.AtomicInteger QA_INSTANCES=new java.util.concurrent.atomic.AtomicInteger();
 private final int qaInstance=QA_INSTANCES.incrementAndGet();private long qaRenderer;
 private void qa(String event,long generation){android.util.Log.i("BobVisualQA077","instance="+qaInstance+" generation="+generation+" event="+event);}
 private int qaTitle(WebView w){try{String title=w.getTitle();'''+title_checks+'''return 0;}catch(Exception ignored){return 0;}}
 @Override protected void onResume(){super.onResume();qa("RESUME",qaRenderer);}
 @Override protected void onPause(){qa("PAUSE",qaRenderer);super.onPause();}
''')
s=once(s,'setResult(RESULT_OK,new Intent().setData(Uri.parse(current))','qa("RETURN",qaRenderer);setResult(RESULT_OK,new Intent().setData(Uri.parse(current))')
s=once(s,'old.destroy();}}','old.destroy();qa("DESTROY",qaRenderer);}}')
s=once(s,'v.setBackgroundColor(Color.WHITE);web=v;','v.setBackgroundColor(Color.WHITE);web=v;qaRenderer=attempt;qa("CREATE",attempt);')
n='return main==null||!rendererOwns(w,attempt,cache)||!handoff076.served(attempt,cache.url)?blocked():response("text/html",main);'
s=once(s,n,'''if(main==null||!rendererOwns(w,attempt,cache)||!handoff076.served(attempt,cache.url))return blocked();qa("SERVE",attempt);
     // Test-only lower response status for one locked synthetic URL. Android
     // itself delivers onReceivedHttpError; never invoke callback artificially.
     if('''+literal(F.R)+'''.equals(cache.url)){qa("INJECT_503",attempt);return new WebResourceResponse("text/plain","UTF-8",503,"QA synthetic renderer response",Collections.singletonMap("Cache-Control","no-store"),new ByteArrayInputStream(new byte[0]));}
     return response("text/html",main);''')
n='if(!rendererOwns(w,attempt,cache)||!loading||!cache.url.equals(url))return;'
s=once(s,n,'qa("FINISH_CALLBACK",attempt);if(!rendererOwns(w,attempt,cache)||!loading||!cache.url.equals(url)){qa("FINISH_HELD",attempt);return;}')
s=once(s,'if(handoff076.displayed(attempt,url)){history.commit','if(handoff076.displayed(attempt,url)){qa("READY_TITLE_"+qaTitle(w),attempt);history.commit')
s=once(s,'if(!handoff076.renderFailed(attempt,url))return;loading=false;','if(!handoff076.renderFailed(attempt,url))return;qa("RENDER_FAIL",attempt);loading=false;')
s=once(s,'if(r.isForMainFrame()&&rendererOwns(w,attempt,cache))renderFailure(attempt,r.getUrl().toString(),"HTTP "+e.getStatusCode());','if(r.isForMainFrame()&&rendererOwns(w,attempt,cache)){qa("HTTP_ERROR_"+e.getStatusCode(),attempt);renderFailure(attempt,r.getUrl().toString(),"HTTP "+e.getStatusCode());}')
s=once(s,'final long attempt=handoff076.begin();lastAttempted=address;','final long attempt=handoff076.begin();qa("BEGIN",attempt);lastAttempted=address;')
s=once(s,'if(closed||!handoff076.fetched(attempt,cache.url))return;lastAttempted=cache.url;','if(closed||!handoff076.fetched(attempt,cache.url))return;qa("FETCHED",attempt);lastAttempted=cache.url;')
s=once(s,'if(closed||!handoff076.fail(attempt))return;loading=false;','if(closed||!handoff076.fail(attempt))return;qa("FETCH_FAIL",attempt);loading=false;')
s=once(s,'closed=true;handoff076.close();navigation.shutdownNow();','qa("CLOSE",qaRenderer);closed=true;handoff076.close();navigation.shutdownNow();')
p.write_text(s)
p=src/'BrowserPanel.java';require(p,'acb7e2b0454e0016b05c0c601b64efb1a486d099f883e109c95d2c0692534bfc');s=p.read_text()
# Passive host branch evidence only; retain exact policy and refusal UI.
n='if(loading||closed||getVisibility()!=View.VISIBLE||visualTicket076.pending()||visualOwner076==null)return;if(!TurnCeiling071.permits(TurnCeiling071.Effect.PUBLIC_READ)){say(TurnCeiling071.MESSAGE);return;}try{'
r='if(loading||closed||getVisibility()!=View.VISIBLE||visualTicket076.pending()||visualOwner076==null){android.util.Log.i("BobVisualHostQA077",loading?"PRE_GUARD_LOADING":closed?"PRE_GUARD_CLOSED":getVisibility()!=View.VISIBLE?"PRE_GUARD_HIDDEN":visualTicket076.pending()?"PRE_GUARD_PENDING":"PRE_GUARD_OWNER");return;}if(!TurnCeiling071.permits(TurnCeiling071.Effect.PUBLIC_READ)){android.util.Log.i("BobVisualHostQA077","LOCAL_HOLD");say(TurnCeiling071.MESSAGE);return;}try{'
s=once(s,n,r)
s=once(s,'host.startActivityForResult(new Intent(host,VisualBrowserActivity.class)','android.util.Log.i("BobVisualHostQA077","VISUAL_START");host.startActivityForResult(new Intent(host,VisualBrowserActivity.class)')
s=once(s,'}catch(Exception e){visualTicket076.cancel();say("Nie udało się otworzyć wizualnej przeglądarki.");','}catch(Exception e){android.util.Log.i("BobVisualHostQA077","VISUAL_START_ERROR");visualTicket076.cancel();say("Nie udało się otworzyć wizualnej przeglądarki.");')
s=once(s,'  return selected;\n }}','  android.util.Log.i("BobVisualHostQA077","ACCEPT");return selected;\n }}')
p.write_text(s)
print("QA-only exact synthetic localhost transport and passive actual native WebView observation; one explicit 503 response, no synthetic callback.")
