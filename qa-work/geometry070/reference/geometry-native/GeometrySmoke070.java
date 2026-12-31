package pl.localagent.ai;
import android.app.*;
import android.content.Intent;
import android.os.*;
import android.webkit.WebView;
import android.util.Log;
import java.io.*;
import java.util.concurrent.*;
import java.nio.charset.StandardCharsets;
import java.security.MessageDigest;
import java.util.Locale;

public final class GeometrySmoke070 extends Instrumentation {
 static final String TAG="BobGeometry070";
 static final String[] NAMES={"ring-before","ring-after","cup-before","cup-after","joined-before","joined-after"};
 static final String[] RECEIPTS={"2ed57527b776d4c7f567beeba1dffb857c1c498992b13994bbb82ce87db57a9e","5e8346427ecfea0d57002b66e26dba10ba337482d02f06b2ac42e6c6793038f5","540a33f3817d617201cccec173b57abfc931ef52d5b9e5e76b1434155425f476","a4677c0fe5407a0783ded32eb9e248ba9a59770f506cc22704dfad8d04dfe3ff","0bffcd667fde3b0b69e2609799ce04eebafb26f8304de15a48c85bc7af241426","1f24b9916de22711719eaa62f126bd2d3d8100119748996859f60f43f7d38d8c"};
 static final String[] GLBS={"744817272e2a6e569e1ff78f65ce253fd64ea212445a977db07d2728e202a4e9","59c3743a0364d7aaaa993fb7da033621a02753ad5598300c5e37c57906b39cec","e2af5e02b8012d4c6c5b761e2afb09330af21e8bab026ff2aa589ddccfc14203","f6e5f39c56d302fa287ab6733cc635c7ae18512e5c3d00cae12e96d71d05f03e","0f384059aca6881951152f544c5387c8924e9564f03167607a8cffdf9cc9d6c2","71c1207a5945a915e033f4e0a2dbc640b1a511c00fc80cc5b9cdce436435321d"};
 static void need(boolean b,String why){if(!b)throw new AssertionError(why);}
 static String sha(byte[] b)throws Exception{StringBuilder s=new StringBuilder();for(byte q:MessageDigest.getInstance("SHA-256").digest(b))s.append(String.format(Locale.ROOT,"%02x",q&255));return s.toString();}
 byte[] asset(String n)throws Exception{try(InputStream in=getTargetContext().getAssets().open(n)){ByteArrayOutputStream o=new ByteArrayOutputStream();byte[] b=new byte[8192];int x;while((x=in.read(b))!=-1){o.write(b,0,x);need(o.size()<1000001,"asset cap");}return o.toByteArray();}}
 @Override public void onCreate(Bundle b){super.onCreate(b);start();}
 Activity activity;byte[] shell,worker;
 void report(String s){Log.i(TAG,s);Bundle b=new Bundle();b.putString("stream",s+"\n");sendStatus(0,b);}
 final class Trial implements OfflineGeometryHost070.Verifier,OfflineGeometryHost070.Completion{
  final GeometryReceiptBridge070 bridge;
  final boolean delay; final CountDownLatch verified=new CountDownLatch(1),release=new CountDownLatch(1),done=new CountDownLatch(1),exited=new CountDownLatch(1);
  volatile int results,holds;volatile byte[] bytes,glb;volatile Throwable error;OfflineGeometryHost070 host;
  Trial(String name,byte[] source,boolean wrong,boolean delay)throws Exception{bridge=TestGeometryReceiptBridge070.bridge(name,source,wrong);this.delay=delay;}
  public boolean verified(byte[] r)throws Exception{try{boolean ok=bridge.verify(r);verified.countDown();if(delay)need(release.await(18,TimeUnit.SECONDS),"fixture timeout");return ok;}finally{exited.countDown();}}
  public void cancel(){bridge.cancel();}
  public void result(byte[] exact){results++;bytes=exact;try{glb=bridge.consume(exact);}catch(Throwable e){error=e;}done.countDown();}
  public void held(){holds++;done.countDown();}
 }
 Trial start(String name,boolean wrong,boolean delay,boolean immediateCancel)throws Exception{
  byte[] source=asset(name+".json");String str=new String(source,StandardCharsets.UTF_8),digest=sha(source);Trial q=new Trial(name,source,wrong,delay);
  runOnMainSync(new Runnable(){public void run(){try{q.host=OfflineGeometryHost070.start(activity,true,true,true,shell,worker,str,digest,q,q);if(immediateCancel)q.host.cancel();}catch(Throwable e){q.error=e;q.done.countDown();}}});return q;
 }
 void success(int i)throws Exception{
  long wall=SystemClock.elapsedRealtime(),cpu=android.os.Process.getElapsedCpuTime();Trial q=start(NAMES[i],false,false,false);
  need(q.done.await(16,TimeUnit.SECONDS),"result timeout");need(q.error==null&&q.results==1&&q.holds==0&&q.bytes!=null&&q.glb!=null,"result held "+NAMES[i]+" "+q.error);
  need(RECEIPTS[i].equals(sha(q.bytes))&&GLBS[i].equals(sha(q.glb)),"Node/JVM hash parity "+NAMES[i]);
  try{q.bridge.consume(q.bytes);throw new AssertionError("replay accepted");}catch(IOException expected){}
  report("PASS "+NAMES[i]+" receipt="+sha(q.bytes)+" glb="+sha(q.glb)+" wall_ms="+(SystemClock.elapsedRealtime()-wall)+" host_cpu_ms="+(android.os.Process.getElapsedCpuTime()-cpu)+" host_pss_kib="+Debug.getPss());
 }
 void held(Trial q,String name)throws Exception{need(q.done.await(17,TimeUnit.SECONDS),"hold timeout");need(q.error==null&&q.holds==1&&q.results==0&&q.bytes==null&&q.glb==null,"unexpected result "+name);report("PASS held "+name);}
 void late(boolean timeout)throws Exception{
  Trial q=start("cup-after",false,true,false);need(q.verified.await(10,TimeUnit.SECONDS),"never reached actual verifier");
  long wait=SystemClock.elapsedRealtime();
  if(!timeout)runOnMainSync(new Runnable(){public void run(){q.host.cancel();}});
  try{held(q,timeout?"host-deadline":"cancel-after-real-verification");if(timeout)need(SystemClock.elapsedRealtime()-wait>=1000,"deadline prematurely fired");}
  finally{q.release.countDown();}
  need(q.exited.await(3,TimeUnit.SECONDS),"late verifier");waitForIdleSync();SystemClock.sleep(300);
  need(q.holds==1&&q.results==0&&q.glb==null,"stale callback");report("PASS stale callback suppressed");
 }
 void csp()throws Exception{
  final CountDownLatch done=new CountDownLatch(1);final String[] seen={null};final WebView[] probe={null};
  runOnMainSync(new Runnable(){public void run(){
   probe[0]=new WebView(activity);probe[0].getSettings().setJavaScriptEnabled(true);probe[0].getSettings().setBlockNetworkLoads(true);
   probe[0].getSettings().setAllowFileAccess(false);probe[0].getSettings().setAllowContentAccess(false);
   probe[0].setWebViewClient(new android.webkit.WebViewClient(){
    @Override public boolean shouldOverrideUrlLoading(WebView w,String u){return true;}
    @Override public void onPageFinished(WebView w,String u){
     w.evaluateJavascript("(function(){window.bobProbe=0;var s=document.createElement('script');s.textContent='window.bobProbe=1';document.head.appendChild(s);return (location.origin==='https://bob-geometry.invalid'&&isSecureContext&&window.bobProbe===0)?'SECURE_CSP_BLOCK':'CSP_FAILED'})()",new android.webkit.ValueCallback<String>(){public void onReceiveValue(String v){seen[0]=v;done.countDown();}});
    }});
   probe[0].loadDataWithBaseURL("https://bob-geometry.invalid/index",new String(shell,StandardCharsets.UTF_8),"text/html","UTF-8",null);
  }});
  try{need(done.await(10,TimeUnit.SECONDS)&&"\"SECURE_CSP_BLOCK\"".equals(seen[0]),"secure origin/CSP native "+seen[0]);report("PASS native secure origin and CSP untrusted inline script blocked");}
  finally{runOnMainSync(new Runnable(){public void run(){probe[0].stopLoading();probe[0].destroy();}});}
 }
 void rejected()throws Exception{
  byte[] source=asset("ring-before.json");String str=new String(source,StandardCharsets.UTF_8),digest=sha(source);Trial q=new Trial("ring-before",source,false,false);byte[] tampered=shell.clone();tampered[0]^=1;
  final Throwable[] error={null};runOnMainSync(new Runnable(){public void run(){try{
   try{OfflineGeometryHost070.start(activity,false,true,true,shell,worker,str,digest,q,q);throw new AssertionError("feature gate");}catch(IOException expected){}
   try{OfflineGeometryHost070.start(activity,true,true,false,shell,worker,str,digest,q,q);throw new AssertionError("idle gate");}catch(IOException expected){}
   try{OfflineGeometryHost070.start(activity,true,true,true,tampered,worker,str,digest,q,q);throw new AssertionError("shell hash");}catch(IOException expected){}
  }catch(Throwable e){error[0]=e;}}});need(error[0]==null&&q.holds==0&&q.results==0,"admission gate "+error[0]);report("PASS disabled/active-model/hash tamper rejected");
 }
 @Override public void onStart(){
  Bundle outcome=new Bundle();try{
   Intent i=new Intent(getTargetContext(),GeometrySmokeActivity070.class);i.addFlags(Intent.FLAG_ACTIVITY_NEW_TASK);activity=startActivitySync(i);waitForIdleSync();
   report("actual sdk="+Build.VERSION.SDK_INT+" webview="+WebView.getCurrentWebViewPackage().versionName+" host_pid="+android.os.Process.myPid()+" baseline_host_pss_kib="+Debug.getPss());need(Build.VERSION.SDK_INT==35,"API35 required");
   shell=asset("shell.html");worker=asset("geometry-worker.mjs");rejected();csp();
   for(int j=0;j<NAMES.length;j++)success(j);
   held(start("ring-after",true,false,false),"wrong independent ray");
   held(start("ring-after",false,false,true),"immediate cancel");
   late(false);late(true);success(3);
   report("PASS actual Android WebView CSG smoke six source/revision, recovery, five fail-closed checks, no project writer");outcome.putString("stream","PASS_GEOMETRY_NATIVE_070\n");finish(Activity.RESULT_OK,outcome);
  }catch(Throwable e){Log.e(TAG,"FAIL",e);outcome.putString("stream","FAIL_GEOMETRY_NATIVE_070 "+e+"\n");finish(Activity.RESULT_CANCELED,outcome);}
 }
}
