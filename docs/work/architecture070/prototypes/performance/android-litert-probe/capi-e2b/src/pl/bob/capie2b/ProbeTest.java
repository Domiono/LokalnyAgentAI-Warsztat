package pl.bob.capie2b;
import android.app.Instrumentation;
import android.content.*;
import android.os.*;
import java.util.concurrent.*;
import java.util.concurrent.atomic.*;
import java.io.*;
import java.nio.charset.*;
import java.nio.ByteBuffer;
import org.json.*;
/** Actual isolated benchmark. Never executes model-produced plans. */
public final class ProbeTest extends Instrumentation {
 static void require(boolean v,String m){if(!v)throw new AssertionError(m);}
 private boolean probeOnly;
 @Override public void onCreate(Bundle b){super.onCreate(b);probeOnly=b!=null&&"true".equals(b.getString("probe_only"));start();}
 static String decode(byte[] b)throws CharacterCodingException{
  return StandardCharsets.UTF_8.newDecoder().onMalformedInput(CodingErrorAction.REPORT).onUnmappableCharacter(CodingErrorAction.REPORT).decode(ByteBuffer.wrap(b)).toString();
 }
 static String text(JSONObject envelope)throws JSONException{
  require("assistant".equals(envelope.optString("role")),"response role");
  require(!envelope.has("tool_calls")&&!envelope.has("channels")&&!envelope.has("thought"),"unexpected tool or channel");
  Object content=envelope.get("content");
  if(content instanceof String)return (String)content;
  require(content instanceof JSONArray,"vendor content shape");
  StringBuilder out=new StringBuilder();JSONArray a=(JSONArray)content;
  for(int i=0;i<a.length();i++){JSONObject p=a.getJSONObject(i);require("text".equals(p.optString("type")),"unexpected nontext");out.append(p.getString("text"));}
  return out.toString();
 }
 static String read(File f)throws IOException{
  require(f.length()>0&&f.length()<65536,"requests size");
  try(FileInputStream in=new FileInputStream(f);ByteArrayOutputStream out=new ByteArrayOutputStream()){
   byte[] b=new byte[4096];int r;while((r=in.read(b))!=-1)out.write(b,0,r);return new String(out.toByteArray(),StandardCharsets.UTF_8);
  }
 }
 static void append(File f,JSONObject json)throws IOException{
  try(FileOutputStream s=new FileOutputStream(f,true)){s.write((json.toString()+"\n").getBytes(StandardCharsets.UTF_8));s.getFD().sync();}
 }
 static Bundle args(String sys,String q,String schema){Bundle b=new Bundle();b.putString("system",sys);b.putString("user",q);b.putString("schema",schema);return b;}
 final class Worker implements AutoCloseable {
  final Context context;final HandlerThread receiver=new HandlerThread("model-qa-receiver");
  final CountDownLatch connected=new CountDownLatch(1),dead=new CountDownLatch(1);
  final AtomicReference<IBinder> binder=new AtomicReference<>();
  final ArrayBlockingQueue<Bundle> replies=new ArrayBlockingQueue<>(1);
  final ServiceConnection link=new ServiceConnection(){
   @Override public void onServiceConnected(ComponentName n,IBinder b){binder.compareAndSet(null,b);connected.countDown();}
   @Override public void onServiceDisconnected(ComponentName n){dead.countDown();}
  };
  Messenger out,in;boolean bound;int pid;
  Worker(Context context)throws Exception{
   this.context=context;receiver.start();
   try{
    in=new Messenger(new Handler(receiver.getLooper(),m->{if(m.what==ProbeService.RESULT)replies.offer(m.getData());return true;}));
    bound=context.bindService(new Intent(context,ProbeService.class),link,Context.BIND_AUTO_CREATE);
    require(bound&&connected.await(15,TimeUnit.SECONDS),"worker connect timeout");
    IBinder raw=binder.get();require(raw!=null,"binder missing");raw.linkToDeath(dead::countDown,0);
    out=new Messenger(raw);Bundle ping=call(ProbeService.PING,null,15);
    pid=ping.getInt("pid");require(pid>0&&pid!=android.os.Process.myPid(),"worker PID");
   } catch(Exception|AssertionError e){close();throw e;}
  }
  Bundle call(int code,Bundle data,int seconds)throws Exception{
   require(replies.isEmpty(),"duplicate reply");
   Message m=Message.obtain(null,code);if(data!=null)m.setData(data);m.replyTo=in;out.send(m);
   Bundle r=replies.poll(seconds,TimeUnit.SECONDS);require(r!=null,"request timeout:"+code);
   require(r.getBoolean("ok"),"worker failure:"+code+" rc="+r.getInt("rc")+" "+r.getString("error"));
   return r;
  }
  File awaitPermit()throws Exception{
   File permit=new File(context.getFilesDir(),"permit-"+pid);
   long end=SystemClock.elapsedRealtime()+30000;
   while(!permit.isFile()&&SystemClock.elapsedRealtime()<end)Thread.sleep(100);
   require(permit.isFile(),"external supervisor admission absent");return permit;
  }
  void admitAndOpen()throws Exception{awaitPermit();call(ProbeService.OPEN,null,180);}
  void stop()throws Exception{call(ProbeService.CLOSE,null,30);out.send(Message.obtain(null,ProbeService.STOP));require(dead.await(10,TimeUnit.SECONDS),"worker Binder death absent");}
  public void close(){if(bound){context.unbindService(link);bound=false;}receiver.quitSafely();}
 }
 static JSONObject rawRow(String id,Bundle response)throws Exception{
  byte[] raw=response.getByteArray("raw");require(raw!=null&&raw.length>0&&raw.length<=65536,"native response missing");
  return new JSONObject().put("id",id).put("ms",response.getLong("ms")).put("raw_b64",android.util.Base64.encodeToString(raw,android.util.Base64.NO_WRAP));
 }
 static String setupSchema(){return "{\"type\":\"object\",\"properties\":{\"answer\":{\"const\":\"ok\"}},\"required\":[\"answer\"],\"additionalProperties\":false}";}
 static void verifySetup(Bundle r)throws Exception{
  JSONObject env=new JSONObject(decode(r.getByteArray("raw")));
  require("stop".equals(env.optString("finish_reason")),"setup missing stop");
  String answer=text(env).trim();require(answer.matches("\\{\\s*\"answer\"\\s*:\\s*\"ok\"\\s*\\}"),"setup exact constrained response");
 }
 @Override public void onStart(){
  Bundle out=new Bundle();Context context=getTargetContext();File result=new File(context.getFilesDir(),"results.jsonl");
  try{
   if(probeOnly){
    require(!new File(context.getFilesDir(),"gemma-4-E2B-it.litertlm").exists(),"no-model preflight has model");
    try(Worker worker=new Worker(context)){require(worker.awaitPermit().delete(),"preflight permit cleanup");worker.stop();out.putInt("worker1_pid",worker.pid);}
    out.putString("result","NO_MODEL_MEMORY_PREFLIGHT_PASS");out.putInt("count",0);finish(android.app.Activity.RESULT_OK,out);return;
   }
   require(!result.exists(),"previous result must not exist");
   JSONObject requests=new JSONObject(read(new File(context.getFilesDir(),"requests.json")));
   String system=requests.getString("system"),dialogueSystem=requests.getString("dialogue_system"),schema=requests.getJSONObject("schema").toString();
   JSONArray cases=requests.getJSONArray("requests");require(cases.length()==24,"locked request count");
   int firstPid;
   try(Worker first=new Worker(context)){
    firstPid=first.pid;first.admitAndOpen();
    Bundle setup=first.call(ProbeService.ASK,args("Return one JSON object.","Return answer ok.",setupSchema()),120);
    append(result,rawRow("setup",setup));verifySetup(setup);
    Bundle cancel=first.call(ProbeService.CANCEL,args("Write a long list in ordinary plain text.","List many distinct everyday objects, separated by commas.",null),150);
    byte[] chunk=cancel.getByteArray("raw");require(chunk!=null&&chunk.length>0,"cancel chunk absent");
    append(result,rawRow("cancel",cancel));
    require(!text(new JSONObject(decode(chunk))).trim().isEmpty(),"cancel before any generated text");
    first.stop();
    append(result,new JSONObject().put("event","cancel_worker_reaped").put("pid",firstPid));
   }
   try(Worker second=new Worker(context)){
    require(second.pid!=firstPid,"worker reused");
    second.admitAndOpen();
    append(result,new JSONObject().put("event","fresh_worker_open").put("pid",second.pid));
    Bundle setup2=second.call(ProbeService.ASK,args("Return one JSON object.","Return answer ok.",setupSchema()),120);
    append(result,rawRow("setup_after_restart",setup2));verifySetup(setup2);
    for(int i=0;i<24;i++){
     JSONObject q=cases.getJSONObject(i);String id=q.getString("id");
     boolean intent=i<16;
     require(id.equals(String.format(java.util.Locale.ROOT,intent?"m%02d":"d%02d",intent?i+1:i-15)),"locked request ID");
     require(q.getString("kind").equals(intent?"intent":"dialogue"),"locked request kind");
     Bundle answer=second.call(ProbeService.ASK,args(intent?system:dialogueSystem,q.getString("text"),intent?schema:null),120);
     append(result,rawRow(id,answer));
    }
    second.stop();
    append(result,new JSONObject().put("event","benchmark_worker_reaped").put("pid",second.pid));
    out.putInt("worker2_pid",second.pid);
   }
   out.putInt("worker1_pid",firstPid);out.putString("result","MODEL_PROPOSALS_COMPLETE");out.putInt("count",24);finish(android.app.Activity.RESULT_OK,out);
  }catch(Throwable failure){
   out.putString("result","MODEL_PROPOSALS_HOLD");out.putString("error",failure.getClass().getName()+": "+failure.getMessage());
   finish(android.app.Activity.RESULT_CANCELED,out);
  }
 }
}
