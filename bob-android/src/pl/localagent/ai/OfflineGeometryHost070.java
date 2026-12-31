package pl.localagent.ai;
import android.app.ActivityManager;
import android.content.Context;
import android.net.Uri;
import android.os.*;
import android.webkit.*;
import android.util.Base64;
import org.json.JSONObject;
import java.io.*;
import java.nio.charset.StandardCharsets;
import java.security.*;
import java.util.*;
/** Feature-OFF isolated WebView candidate transport, not public browser or model entry point. */
final class OfflineGeometryHost070 {
 static final boolean ENABLED=false;
 private static final String ORIGIN="https://bob-geometry.invalid",PAGE=ORIGIN+"/index";
 private static final String WORKER_SHA="8a9ae91eac9b463f00f0250b7af13c46ee9e91565e9b93ab018182a9d5086ddb";
 private static final String SHELL_SHA="7a9e2eb85d9c2843e43f3d7e7ba65cb9a4ac083ce4f96671be2e576d5f512318";
 private static final int CHUNK=32768,MAX_WORKER=1000000,MAX_RESULT=480128;
 interface Verifier{boolean verified(byte[] receipt)throws Exception;void cancel();}
 interface Completion{void result(byte[] exactReceipt);void held();}
 private final Handler main=new Handler(Looper.getMainLooper());
 private final WebView view;private final String id,source,sourceSha,workerEncoded;private final int workerBytes;
 private final Verifier verifier;private final Completion callback;
 private WebMessagePort port;private boolean finished,started,verifying,resultStarted,readySeen,workerFinished;private String stage="init";private int eventCount;
 private int workerSeq,resultSeq,resultCount,resultSize;private String resultSha;
 private final StringBuilder result=new StringBuilder();private final Runnable timeout=new Runnable(){public void run(){diag("deadline");hold();}};
 private void diag(String s){if(eventCount++<160&&s.matches("[a-zA-Z0-9_]{1,110}"))android.util.Log.i("BobGeometry070","HOST_"+s);}
 static void need(boolean b)throws IOException{if(!b)throw new IOException("Geometry held");}
 private static String sha(byte[] b)throws Exception{
  StringBuilder s=new StringBuilder();for(byte q:MessageDigest.getInstance("SHA-256").digest(b))s.append(String.format(Locale.ROOT,"%02x",q&255));return s.toString();
 }
 private static String nonce(){byte[] x=new byte[16];new SecureRandom().nextBytes(x);StringBuilder s=new StringBuilder();for(byte b:x)s.append(String.format(Locale.ROOT,"%02x",b&255));return s.toString();}
 private static boolean admitted(Context c){
  ActivityManager am=(ActivityManager)c.getSystemService(Context.ACTIVITY_SERVICE);if(am==null)return false;
  ActivityManager.MemoryInfo m=new ActivityManager.MemoryInfo();am.getMemoryInfo(m);
  return !m.lowMemory&&m.availMem>=Math.max(768L*1024*1024,2L*m.threshold);
 }
 // Host UI must supply observed text-worker idle state and explicit permission.
 // This prototype is not registered at any production route.
 static OfflineGeometryHost070 start(Context context,boolean featureEnabled,boolean explicitReview,boolean textModelIdle,
       byte[] shell,byte[] worker,String source,String expectedSourceSha,Verifier verifier,Completion callback)throws Exception{
  need(Looper.myLooper()==Looper.getMainLooper()&&featureEnabled&&explicitReview&&textModelIdle&&admitted(context));
  need(shell!=null&&shell.length<=8192&&worker!=null&&worker.length<=MAX_WORKER);shell=shell.clone();worker=worker.clone();
  need(SHELL_SHA.equals(sha(shell))&&WORKER_SHA.equals(sha(worker)));
  need(source!=null&&source.getBytes(StandardCharsets.UTF_8).length<=16384&&sha(source.getBytes(StandardCharsets.UTF_8)).equals(expectedSourceSha)&&verifier!=null&&callback!=null);
  return new OfflineGeometryHost070(context,shell,worker,source,expectedSourceSha,verifier,callback);
 }
 private OfflineGeometryHost070(Context context,byte[] shell,byte[] worker,String source,String sourceSha,Verifier verifier,Completion cb){
  this.id=nonce();this.source=source;this.sourceSha=sourceSha;this.workerBytes=worker.length;this.workerEncoded=Base64.encodeToString(worker,Base64.NO_WRAP);this.verifier=verifier;this.callback=cb;
  view=new WebView(context);WebSettings s=view.getSettings();s.setJavaScriptEnabled(true);s.setAllowFileAccess(false);s.setAllowContentAccess(false);s.setAllowFileAccessFromFileURLs(false);s.setAllowUniversalAccessFromFileURLs(false);s.setBlockNetworkLoads(true);s.setDomStorageEnabled(false);s.setDatabaseEnabled(false);s.setGeolocationEnabled(false);s.setSupportMultipleWindows(false);s.setJavaScriptCanOpenWindowsAutomatically(false);s.setMixedContentMode(WebSettings.MIXED_CONTENT_NEVER_ALLOW);
  view.setWebChromeClient(new WebChromeClient(){@Override public boolean onConsoleMessage(ConsoleMessage m){String msg=m.message();if(msg!=null&&msg.matches("BOBGEOM070_[a-zA-Z0-9_]{1,90}"))diag(msg);return true;}});
  view.setWebViewClient(new WebViewClient(){
   @Override public boolean shouldOverrideUrlLoading(WebView w,String u){return true;}
   @Override public boolean shouldOverrideUrlLoading(WebView w,WebResourceRequest r){return true;}
   @Override public WebResourceResponse shouldInterceptRequest(WebView w,WebResourceRequest r){return new WebResourceResponse("text/plain","UTF-8",new ByteArrayInputStream(new byte[0]));}
   @Override public boolean onRenderProcessGone(WebView w,RenderProcessGoneDetail d){diag("renderer_gone_"+(finished?"after_finish":"active")+"_crash_"+d.didCrash());hold();return true;}
   @Override public void onPageFinished(WebView w,String u){
    if(finished||started)return;stage="page_finished";if(!PAGE.equals(u)){diag("page_url_mismatch");hold();return;}started=true;diag("page_origin_ok");
    try{
     WebMessagePort[] channels=view.createWebMessageChannel();port=channels[0];
     port.setWebMessageCallback(new WebMessagePort.WebMessageCallback(){@Override public void onMessage(WebMessagePort p,WebMessage m){receive(m.getData());}},main);
     JSONObject msg=new JSONObject().put("kind","init").put("id",id).put("workerSha",WORKER_SHA).put("workerBytes",workerBytes).put("source",source).put("sourceSha",sourceSha);
     stage="init_post";diag("init_source_hash_checked");view.postWebMessage(new WebMessage(msg.toString(),new WebMessagePort[]{channels[1]}),Uri.parse(ORIGIN));
    }catch(Exception e){diag("init_exception_"+stage);hold();}
   }
  });
  main.postDelayed(timeout,12000);
  view.loadDataWithBaseURL(PAGE,new String(shell,StandardCharsets.UTF_8),"text/html","UTF-8",null);
 }
 private void send(JSONObject m)throws Exception{need(!finished&&port!=null);m.put("id",id);port.postMessage(new WebMessage(m.toString()));}
 private static void keys(JSONObject m,String... expected)throws Exception{Set<String> found=new HashSet<>();Iterator<String> keys=m.keys();while(keys.hasNext())found.add(keys.next());need(found.equals(new HashSet<>(Arrays.asList(expected))));}
 private void workerChunk()throws Exception{
  int start=workerSeq*CHUNK;
  if(start>=workerEncoded.length()){diag("worker_all_chunks_acked_"+workerSeq);need(!workerFinished);workerFinished=true;send(new JSONObject().put("kind","worker_finish").put("count",workerSeq));return;}
  send(new JSONObject().put("kind","worker_chunk").put("seq",workerSeq).put("data",workerEncoded.substring(start,Math.min(start+CHUNK,workerEncoded.length()))));
 }
 private void receive(String data){
  if(finished)return;
  try{
   need(data!=null&&data.length()<=CHUNK+1000);JSONObject m=new JSONObject(data);need(id.equals(m.getString("id")));
   String kind=m.getString("kind");stage=Arrays.asList("ready","ack","result_start","result_chunk","done","held").contains(kind)?kind:"unknown";
   switch(kind){
    case "ready":keys(m,"kind","id");need(!readySeen&&workerSeq==0&&!resultStarted);readySeen=true;diag("ready");workerChunk();break;
    case "ack":keys(m,"kind","id","seq");need(readySeen&&!workerFinished&&!resultStarted&&m.opt("seq") instanceof Integer&&m.getInt("seq")==workerSeq&&workerSeq*CHUNK<workerEncoded.length());workerSeq++;if(workerSeq==1||workerSeq%8==0)diag("ack_"+workerSeq);workerChunk();break;
    case "result_start":
     keys(m,"kind","id","sha","size","count");need(!resultStarted&&workerFinished&&m.opt("size") instanceof Integer&&m.opt("count") instanceof Integer&&workerSeq*CHUNK>=workerEncoded.length());diag("result_start");resultStarted=true;resultSize=m.getInt("size");resultSha=m.getString("sha");resultCount=m.getInt("count");
     need(resultSize>=128&&resultSize<=MAX_RESULT&&resultSha.matches("[a-f0-9]{64}")&&resultCount==(((resultSize+2)/3)*4+CHUNK-1)/CHUNK);break;
    case "result_chunk":
     keys(m,"kind","id","seq","data");need(m.opt("seq") instanceof Integer&&resultStarted&&!verifying&&m.getInt("seq")==resultSeq&&resultSeq<resultCount);
     String value=m.getString("data");int max=((resultSize+2)/3)*4;
     need(value.matches("[A-Za-z0-9+/=]+")&&value.length()==Math.min(CHUNK,max-result.length())&&result.length()+value.length()<=max);
     result.append(value);send(new JSONObject().put("kind","result_ack").put("seq",resultSeq));resultSeq++;break;
    case "done":
     keys(m,"kind","id","sha","size");need(m.opt("size") instanceof Integer&&resultStarted&&!verifying&&resultSeq==resultCount&&m.getInt("size")==resultSize&&resultSha.equals(m.getString("sha")));
     byte[] b=Base64.decode(result.toString(),Base64.NO_WRAP);need(b.length==resultSize&&resultSha.equals(sha(b)));result.setLength(0);verifying=true;diag("receipt_hash_verified");
     // Keep independent validation away from the UI thread, no artifact until it succeeds.
     new Thread(new Runnable(){public void run(){boolean good=false;try{good=verifier.verified(b);}catch(Exception ignored){}final boolean ok=good;main.post(new Runnable(){public void run(){if(finished){diag("late_verifier_suppressed");return;}if(ok){diag("semantic_verified");finish();callback.result(b);}else{diag("semantic_held");hold();}}});}},"geometry-proof").start();break;
    default:hold();
   }
  }catch(Exception e){diag("port_reject_"+stage);hold();}
 }
 void cancel(){if(Looper.myLooper()!=Looper.getMainLooper()){main.post(new Runnable(){public void run(){cancel();}});return;}hold();}
 private void hold(){if(finished)return;diag("hold_"+stage);try{verifier.cancel();}catch(Exception ignored){}finish();callback.held();}
 private void finish(){
  if(finished)return;diag("cleanup_"+stage);finished=true;main.removeCallbacks(timeout);result.setLength(0);
  if(port!=null){try{port.postMessage(new WebMessage(new JSONObject().put("kind","cancel").put("id",id).toString()));}catch(Exception ignored){}try{port.close();}catch(Exception ignored){}}
  view.stopLoading();view.destroy();
 }
}
