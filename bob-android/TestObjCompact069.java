package pl.localagent.ai;
import java.io.*;
import java.util.*;
import java.nio.file.Files;
import android.os.Debug;
public final class TestObjCompact069 {
 static void yes(boolean v,String m){if(!v)throw new AssertionError(m);}
 static long allocated(){return Long.parseLong(Debug.getRuntimeStat("art.gc.bytes-allocated"));}
 static long median(long[] x){Arrays.sort(x);return x[x.length/2];}
 static String report(File f,boolean opt)throws Exception{
  String text=new String(Files.readAllBytes(f.toPath()),java.nio.charset.StandardCharsets.UTF_8);
  return opt?ObjAudit059.report(text):ObjAuditReference069.report(text);
 }
 static void held(String t,boolean opt){
  try{if(opt)ObjAudit059.report(t);else ObjAuditReference069.report(t);throw new AssertionError("invalid accepted");}
  catch(IllegalArgumentException expected){}
 }
 static String repeat(String s,int n){StringBuilder b=new StringBuilder();for(int i=0;i<n;i++)b.append(s);return b.toString();}
 public static void main(String[] args)throws Exception{
  File root=new File(args[0]),large=new File(root,"large.obj");
  Map<File,byte[]> digests=new HashMap<>();
  for(File f:root.listFiles()){byte[] raw=Files.readAllBytes(f.toPath());digests.put(f,java.security.MessageDigest.getInstance("SHA-256").digest(raw));if(f.getName().equals("bad.obj")){for(boolean opt:new boolean[]{false,true})held(new String(raw,java.nio.charset.StandardCharsets.UTF_8),opt);}else yes(report(f,false).equals(report(f,true)),f.getName()+" exact");}
  String answer=report(large,true);yes(answer.contains("ściany z poprawnym zakresem indeksów 21002, błędne 2"),"large fixture actual answer: "+answer);
  for(String s:new String[]{"# only","v 0 0 0"+"\\\\","f "+repeat("1 ",8001),repeat("v 0 0 0\n",50001),repeat("f "+repeat("1 ",500)+"\n",401),repeat("#",2000001)})for(boolean opt:new boolean[]{false,true})held(s,opt);
  long[] oa=new long[3],na=new long[3],ot=new long[3],nt=new long[3];
  for(int i=0;i<3;i++){
   long a=allocated(),t=System.nanoTime();String left=report(large,false);ot[i]=System.nanoTime()-t;oa[i]=allocated()-a;
   a=allocated();t=System.nanoTime();String right=report(large,true);nt[i]=System.nanoTime()-t;na[i]=allocated()-a;
   yes(answer.equals(left)&&left.equals(right),"large exact");
  }
  long o=median(oa),n=median(na);
  yes(o>n+10*1024*1024,"allocation saving");
  for(Map.Entry<File,byte[]> e:digests.entrySet())yes(Arrays.equals(e.getValue(),java.security.MessageDigest.getInstance("SHA-256").digest(Files.readAllBytes(e.getKey().toPath()))),"source unchanged");
  System.out.println("OBJ compact069 actual bytes="+large.length()+" old_alloc="+o+" new_alloc="+n+" old_ns="+median(ot)+" new_ns="+median(nt)+" 82 exact reports and 6 invalid held; unchanged PASS");
 }
}
