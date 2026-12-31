package pl.bob.capie2b;
import android.app.Service;
import android.content.Intent;
import android.os.*;
import java.io.*;
import java.nio.charset.StandardCharsets;
import org.json.*;
/** Dedicated private process. Worker handles exactly one request at a time. */
public final class ProbeService extends Service {
 static final int PING=1, OPEN=2, ASK=3, CANCEL=4, CLOSE=5, STOP=6, RESULT=7;
 private HandlerThread thread;
 private Messenger endpoint;
 private boolean open;
 private static byte[] utf(String s){return s.getBytes(StandardCharsets.UTF_8);}
 private static String msg(String role,String text)throws JSONException{return new JSONObject().put("role",role).put("content",new JSONArray().put(new JSONObject().put("type","text").put("text",text))).toString();}
 private static long memAvailableKb()throws IOException {
  try(BufferedReader r=new BufferedReader(new FileReader("/proc/meminfo"))){String line;while((line=r.readLine())!=null)if(line.startsWith("MemAvailable:"))return Long.parseLong(line.trim().split("\\s+")[1]);}
  throw new IOException("MemAvailable absent");
 }
 @Override public void onCreate(){
  super.onCreate();thread=new HandlerThread("model-experiment-worker");thread.start();
  endpoint=new Messenger(new Handler(thread.getLooper(),m->{
   if(m.what==STOP){android.os.Process.killProcess(android.os.Process.myPid());return true;}
   if(m.replyTo==null)return false;
   Bundle b=new Bundle();b.putInt("pid",android.os.Process.myPid());
   try {
    int code=m.what;
    if(code==PING){b.putBoolean("ok",true);}
    else if(code==OPEN){
     if(open)throw new IllegalStateException("Duplicate engine");
     File permit=new File(getFilesDir(),"permit-"+android.os.Process.myPid());
     if(!permit.isFile()||permit.length()!=0||memAvailableKb()<3984589L)throw new IllegalStateException("No current RAM admission");
     if(!permit.delete())throw new IOException("Admission replay refused");
     File model=new File(getFilesDir(),"gemma-4-E2B-it.litertlm");
     if(!model.isFile()||model.length()!=2481831936L)throw new IOException("Pinned model length");
     File cache=new File(getCacheDir(),"model070");if(!cache.isDirectory()&&!cache.mkdirs())throw new IOException("Cache");
     int rc=NativeModel.open(utf(model.getAbsolutePath()),utf(cache.getAbsolutePath()));
     b.putInt("rc",rc);open=rc==0;b.putBoolean("ok",open);
    } else if(code==CLOSE){
     if(open){NativeModel.close();open=false;}b.putBoolean("ok",true);
    } else if(code==ASK||code==CANCEL){
     if(!open)throw new IllegalStateException("Engine not open");
     Bundle req=m.getData();String system=req.getString("system"),user=req.getString("user"),schema=req.getString("schema");
     if(system==null||user==null||system.length()>12000||user.length()>4000)throw new IllegalArgumentException("Bounded synthetic input");
     long begin=SystemClock.elapsedRealtime();
     byte[] raw=code==CANCEL?NativeModel.cancelProbe(utf(msg("system",system)),utf(msg("user",user))):
      NativeModel.ask(utf(msg("system",system)),utf(msg("user",user)),schema==null?null:utf(schema));
     b.putLong("ms",SystemClock.elapsedRealtime()-begin);
     b.putInt("rc",NativeModel.error());b.putBoolean("ok",raw!=null);if(raw!=null)b.putByteArray("raw",raw);
    } else throw new IllegalArgumentException("Unknown command");
   } catch(Throwable ex){b.putBoolean("ok",false);b.putString("error",ex.getClass().getName()+": "+ex.getMessage());}
   Message reply=Message.obtain(null,RESULT);reply.setData(b);try{m.replyTo.send(reply);}catch(RemoteException ignored){}return true;
  }));
 }
 @Override public IBinder onBind(Intent intent){return endpoint.getBinder();}
 @Override public void onDestroy(){if(thread!=null)thread.quitSafely();super.onDestroy();}
}
