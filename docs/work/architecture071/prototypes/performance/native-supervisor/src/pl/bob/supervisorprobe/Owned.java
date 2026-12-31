package pl.bob.supervisorprobe;
import android.content.Context;
import android.os.Process;
import android.os.SystemClock;
import android.app.ActivityManager;
import android.system.Os;
import android.system.OsConstants;
import android.system.ErrnoException;
import java.io.*;
import java.nio.charset.StandardCharsets;
import java.util.concurrent.TimeUnit;
import java.util.regex.*;
import org.json.*;
/** Synthetic probe only. PIDs used to read evidence, never to send signals. */
final class Owned {
 static void need(boolean b,String why)throws IOException{if(!b)throw new IOException(why);}
 static final int CAP_KB=262144,FLOOR_KB=262144,INITIAL_KB=524288;
 static final class Id {
  final long pid,ppid,start,uid,hwm;
  Id(long p,long pp,long s,long u,long h){pid=p;ppid=pp;start=s;uid=u;hwm=h;}
  JSONArray json(){return new JSONArray().put(pid).put(ppid).put(start).put(uid).put(hwm);}
  static Id json(JSONArray a)throws Exception{return new Id(a.getLong(0),a.getLong(1),a.getLong(2),a.getLong(3),a.getLong(4));}
 }
 static String read(File f,int cap)throws Exception{
  try(FileInputStream in=new FileInputStream(f);ByteArrayOutputStream out=new ByteArrayOutputStream()){
   byte[] b=new byte[512];int n;while((n=in.read(b))!=-1){need(out.size()+n<=cap,"bounded read");out.write(b,0,n);}return out.toString("UTF-8");
  }
 }
 static Id identity(long pid)throws Exception{
  need(pid>1&&pid<Integer.MAX_VALUE,"invalid evidence PID");
  String dir="/proc/"+pid;
  try{Os.stat(dir);}catch(ErrnoException e){if(e.errno==OsConstants.ENOENT)return null;throw e;}
  try{
   String s=read(new File(dir,"stat"),8192);int end=s.lastIndexOf(')');need(end>0,"invalid stat");String[] a=s.substring(end+2).trim().split("\\s+");need(a.length>19,"short stat");
   String status=read(new File(dir,"status"),16384);Matcher u=Pattern.compile("(?m)^Uid:\\s+(\\d+)").matcher(status),h=Pattern.compile("(?m)^VmHWM:\\s+(\\d+)\\s+kB").matcher(status);
   need(u.find(),"identity UID unavailable");
   boolean hasHwm=h.find();
   need(hasHwm||a[0].equals("Z")||a[0].equals("X"),"identity memory unavailable");
   return new Id(pid,Long.parseLong(a[1]),Long.parseLong(a[19]),Long.parseLong(u.group(1)),hasHwm?Long.parseLong(h.group(1)):0);
  }catch(FileNotFoundException e){try{Os.stat(dir);}catch(ErrnoException x){if(x.errno==OsConstants.ENOENT)return null;throw x;}throw e;}
 }
 static boolean same(Id old,Id now){return now!=null&&old.pid==now.pid&&old.start==now.start&&old.uid==now.uid;}
 static boolean live(Id x)throws Exception{return same(x,identity(x.pid));}
 static long available(Context c)throws Exception{
  ActivityManager a=(ActivityManager)c.getSystemService(Context.ACTIVITY_SERVICE);need(a!=null,"missing activity manager");ActivityManager.MemoryInfo m=new ActivityManager.MemoryInfo();a.getMemoryInfo(m);need(!m.lowMemory,"OS memory pressure");return m.availMem/1024L;
 }
 static long peak=0,minFree=Long.MAX_VALUE;
 static void memory(Context c,Id... children)throws Exception{
  long free=available(c);minFree=Math.min(minFree,free);need(free>=FLOOR_KB,"guest RAM reserve");Id self=identity(Process.myPid());need(self!=null,"self identity missing");long total=self.hwm;
  java.util.HashSet<Long> seen=new java.util.HashSet<>();seen.add(self.pid);
  for(Id old:children){if(old==null||!seen.add(old.pid))continue;Id now=identity(old.pid);if(same(old,now))total+=now.hwm;}
  peak=Math.max(peak,total);need(total<=CAP_KB,"aggregate VmHWM cap");
 }
 final java.lang.Process owner;final File log;final String mode;final Id self,supervisor,child;
 Owned(Context ctx,String mode)throws Exception{
  need(mode.equals("normal")||mode.equals("stubborn")||mode.equals("qa-self-crash"),"invalid fixture enum");
  memory(ctx); // fail closed before creating any synthetic native child
  this.mode=mode;self=identity(Process.myPid());need(self!=null&&self.uid==Process.myUid(),"self evidence");
  File lib=new File(ctx.getApplicationInfo().nativeLibraryDir).getCanonicalFile();
  File exe=new File(lib,"libbob_owned_supervisor.so"),worker=new File(lib,"libbob_qa_worker.so");
  need(exe.isFile()&&worker.isFile()&&exe.canExecute()&&worker.canExecute()&&exe.getCanonicalFile().getParentFile().equals(lib)&&worker.getCanonicalFile().getParentFile().equals(lib),"fixed native sibling unavailable");
  log=File.createTempFile("supervisor-071-",".txt",ctx.getCacheDir());
  owner=new ProcessBuilder(exe.getAbsolutePath(),mode).redirectErrorStream(true).redirectOutput(log).start();
  Id sup=null,ch=null;
  try{
   long until=SystemClock.elapsedRealtime()+3000;
   Pattern p=Pattern.compile("(?m)^SUPERVISOR parent=(\\d+) self=(\\d+) child=(\\d+)$"),w=Pattern.compile("(?m)^WORKER_READY self=(\\d+) parent=(\\d+) mode=(normal|stubborn)$");
   while(SystemClock.elapsedRealtime()<until&&owner.isAlive()){
    String s=read(log,16384);Matcher a=p.matcher(s),b=w.matcher(s);
    if(a.find()&&b.find()){
     long pp=Long.parseLong(a.group(1)),sp=Long.parseLong(a.group(2)),cp=Long.parseLong(a.group(3));
     need(pp==self.pid&&sp!=cp&&sp!=self.pid&&cp!=self.pid&&Long.parseLong(b.group(1))==cp&&Long.parseLong(b.group(2))==sp&&b.group(3).equals(mode.equals("normal")?"normal":"stubborn"),"receipt identity mismatch");
     sup=identity(sp);ch=identity(cp);
     need(sup!=null&&ch!=null&&sup.ppid==self.pid&&ch.ppid==sup.pid&&sup.uid==self.uid&&ch.uid==self.uid,"actual ancestry mismatch");
     memory(ctx,sup,ch);break;
    }
    SystemClock.sleep(20);
   }
   need(sup!=null&&ch!=null,"bounded startup not confirmed");
  }catch(Exception e){try{owner.getOutputStream().close();owner.destroy();owner.waitFor(5,TimeUnit.SECONDS);}catch(Exception ignored){}throw e;}
  supervisor=sup;child=ch;
 }
 JSONObject proof()throws Exception{return new JSONObject().put("self",self.json()).put("supervisor",supervisor.json()).put("child",child.json()).put("log",log.getName());}
 static void gone(Id id,long capMs)throws Exception{
  long until=SystemClock.elapsedRealtime()+capMs;while(SystemClock.elapsedRealtime()<until&&live(id))SystemClock.sleep(30);need(!live(id),"owned identity still in /proc");
 }
 static String checkReaped(File f,Id child,boolean force)throws Exception{
  String s=read(f,16384);need(!s.contains("UNCERTAIN")&&s.contains("TERM_OWNED child="+child.pid+"\n"),"no exact TERM proof");
  need(s.contains("KILL_OWNED child="+child.pid+"\n")==force,"force proof mismatch");
  need(s.contains("REAPED child="+child.pid+" phase="+(force?2:1)+" exit=-1 signal="+(force?9:15)+"\n"),"no exact waitpid proof");
  return s;
 }
 String stop(boolean eof,boolean force)throws Exception{
  if(eof)owner.getOutputStream().close();else owner.destroy(); // Android inherited SIGTERM; wrapper owns escalation.
  need(owner.waitFor(5,TimeUnit.SECONDS)&&owner.exitValue()==0,"wrapper did not prove orderly exit");
  String s=checkReaped(log,child,force);gone(child,3000);gone(supervisor,3000);return s;
 }
 void cleanup(){try{if(owner.isAlive()){owner.getOutputStream().close();owner.destroy();owner.waitFor(5,TimeUnit.SECONDS);}}catch(Exception ignored){}}
}
