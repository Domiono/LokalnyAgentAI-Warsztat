package pl.bob.supervisorprobe;
import android.app.*;import android.content.*;import android.os.*;import android.util.AtomicFile;import java.io.*;import java.util.*;import java.util.concurrent.TimeUnit;import java.util.regex.*;import org.json.*;
/** Actual pinned x86 llama binary, no weights. Owner is this disposable instrumentation worker. */
public final class ModelProbeTest extends Instrumentation{
 static final long CAP=393216,FLOOR=524288,INITIAL=1048576;
 static long peak,minFree=Long.MAX_VALUE;
 /** Exact observed version for full source SHA and pinned NDK verified at build. */
 static boolean exactVersion(String text){return "version: 1.2.0-dev (build 1, commit 7b923e6)\nbuilt with Clang 19.0.1 for Android x86_64\n".equals(text);}
 static void sample(Context c,Owned.Id... ids)throws Exception{
  long f=Owned.available(c);minFree=Math.min(minFree,f);Owned.need(f>=FLOOR,"guest free floor");
  Owned.Id me=Owned.identity(android.os.Process.myPid());Owned.need(me!=null,"owner");long total=me.hwm;
  for(Owned.Id old:ids){if(old==null)continue;Owned.Id now=Owned.identity(old.pid);if(Owned.same(old,now))total+=now.hwm;}
  peak=Math.max(peak,total);Owned.need(total<=CAP,"aggregate HWM cap");
 }
 static void save(File path,JSONObject row)throws Exception{
  byte[] b=row.toString().getBytes("UTF-8");Owned.need(b.length<16384,"journal cap");AtomicFile f=new AtomicFile(path);FileOutputStream o=f.startWrite();
  try{o.write(b);o.getFD().sync();f.finishWrite(o);}catch(Exception e){f.failWrite(o);throw e;}
  Owned.need(Arrays.equals(f.readFully(),b),"durable exact journal");
 }
 static JSONObject run(Context c,String mode,File dir,Owned.Id owner)throws Exception{
  long t=SystemClock.elapsedRealtime();sample(c);Owned.need(dir.mkdir(),"unique private mode directory");
  File lib=new File(c.getApplicationInfo().nativeLibraryDir).getCanonicalFile(),exe=new File(lib,"libbob_model_supervisor.so"),server=new File(lib,"libagent_server.so");
  Owned.need(exe.isFile()&&exe.canExecute()&&server.isFile()&&server.canExecute()&&exe.getCanonicalFile().getParentFile().equals(lib)&&server.getCanonicalFile().getParentFile().equals(lib),"fixed package siblings");
  File invalid=new File(dir,"invalid-model071.gguf"),journal=new File(dir,"journal.json"),control=new File(dir,"control.log"),log=new File(dir,"engine071.log");
  if(mode.equals("invalid")){Owned.need(invalid.createNewFile(),"unique 4 byte fixture");try(FileOutputStream o=new FileOutputStream(invalid)){o.write(new byte[]{'N','O','P','E'});o.getFD().sync();}}
  String gen=UUID.randomUUID().toString().replace("-","");JSONObject prepared=new JSONObject().put("generation",gen).put("mode",mode).put("phase","prepared").put("owner",owner.json());save(journal,prepared);
  java.lang.Process p=new ProcessBuilder(exe.getAbsolutePath(),gen,mode).directory(dir).redirectErrorStream(true).redirectOutput(control).start();
  Owned.Id wrapper=null,child=null;
  try{
   Pattern spawn=Pattern.compile("^SPAWN gen="+gen+" mode="+mode+" parent=(\\d+) self=(\\d+) child=(\\d+)\\n$");
   long until=SystemClock.elapsedRealtime()+2500;String raw="";
   while(SystemClock.elapsedRealtime()<until&&p.isAlive()){
    if(control.isFile()){raw=Owned.read(control,8192);Matcher m=spawn.matcher(raw);if(m.matches()){
      Owned.need(Long.parseLong(m.group(1))==owner.pid,"actual owner");wrapper=Owned.identity(Long.parseLong(m.group(2)));child=Owned.identity(Long.parseLong(m.group(3)));
      Owned.need(wrapper!=null&&child!=null&&wrapper.ppid==owner.pid&&child.ppid==wrapper.pid&&owner.uid==wrapper.uid&&owner.uid==child.uid&&owner.pid!=wrapper.pid&&owner.pid!=child.pid&&wrapper.pid!=child.pid,"actual direct fork identities");break;}}
    SystemClock.sleep(15);
   }
   Owned.need(wrapper!=null&&child!=null,"preexec owned identity");
   JSONObject running=new JSONObject(prepared.toString()).put("phase","running").put("wrapper",wrapper.json()).put("child",child.json());save(journal,running);sample(c,wrapper,child);
   p.getOutputStream().write('G');p.getOutputStream().flush();
   until=SystemClock.elapsedRealtime()+12000;while(p.isAlive()&&SystemClock.elapsedRealtime()<until){sample(c,wrapper,child);SystemClock.sleep(25);}
   Owned.need(!p.isAlive()&&p.waitFor(1,TimeUnit.SECONDS),"wrapper timeout HOLD");
   int expected=mode.equals("version")?0:1;Owned.need(p.exitValue()==expected,"actual exit mismatch");
   String exact=Owned.read(control,8192);
   String want="SPAWN gen="+gen+" mode="+mode+" parent="+owner.pid+" self="+wrapper.pid+" child="+child.pid+"\nGO gen="+gen+" child="+child.pid+"\nREAPED gen="+gen+" child="+child.pid+" phase=0 exit="+expected+" signal=0\n";
   Owned.need(exact.equals(want),"exact native generation/waitpid receipt");
   Owned.gone(wrapper,2000);Owned.gone(child,2000);Owned.need(Owned.live(owner),"owner survived");sample(c);
   String text=Owned.read(log,65536);Owned.need(mode.equals("version")?exactVersion(text):text.contains("invalid magic characters: 'NOPE', expected 'GGUF'")&&text.contains("exiting due to model loading error"),"real pinned engine diagnostic");
   Owned.need(!text.contains("couldn't bind HTTP server socket")&&!text.contains("exiting due to HTTP server error")&&!text.contains("CANNOT LINK EXECUTABLE")&&!text.contains("model loaded"),"invalid path not proven");
   if(mode.equals("invalid"))Owned.need(invalid.length()==4&&Owned.read(invalid,4).equals("NOPE"),"invalid fixture unchanged");
   else Owned.need(!invalid.exists(),"no fixture for version");
   JSONObject result=new JSONObject(running.toString()).put("phase","reaped").put("wrapper_exit",p.exitValue()).put("receipt",exact).put("engine_log",text).put("native_waitpid",true).put("wrapper_gone",true).put("child_gone",true).put("owner_alive",true).put("elapsed_ms",SystemClock.elapsedRealtime()-t).put("fixture_bytes",invalid.exists()?4:0);
   save(journal,result);return result;
  }finally{try{p.getOutputStream().close();if(p.isAlive())p.waitFor(5,TimeUnit.SECONDS);}catch(Exception ignored){}}
 }
 @Override public void onCreate(Bundle b){super.onCreate(b);start();}
 @Override public void onStart(){
  Bundle status=new Bundle();JSONArray rows=new JSONArray();int rc=Activity.RESULT_CANCELED;
  try{Context c=getTargetContext();long initial=Owned.available(c);Owned.need(initial>=INITIAL,"initial available");minFree=initial;Owned.Id owner=Owned.identity(android.os.Process.myPid());Owned.need(owner!=null,"owner");
   rows.put(run(c,"version",new File(c.getCacheDir(),"version071"),owner));rows.put(run(c,"invalid",new File(c.getCacheDir(),"invalid071"),owner));
   status.putString("result","PINNED_NO_MODEL_OWNER_PASS");status.putString("diagnostic",new JSONObject().put("initial_available_kb",initial).put("minimum_sampled_available_kb",minFree).put("sampled_peak_kb",peak).put("cases",rows).toString());rc=Activity.RESULT_OK;
  }catch(Exception|AssertionError e){status.putString("result","HOLD");status.putString("error",e.toString());status.putString("partial",rows.toString());}
  finally{finish(rc,status);}
 }
}
