package pl.localagent.ai;
import java.io.*;
import java.util.*;
import android.os.Debug;
public final class TestZipCompare069{
 static void yes(boolean v,String m){if(!v)throw new AssertionError(m);}
 static long allocated(){return Long.parseLong(Debug.getRuntimeStat("art.gc.bytes-allocated"));}
 static long median(long[] values){Arrays.sort(values);return values[values.length/2];}
 static byte[] hash(File file)throws Exception{
  java.security.MessageDigest d=java.security.MessageDigest.getInstance("SHA-256");byte[] b=new byte[65536];int n;
  try(InputStream in=new FileInputStream(file)){while((n=in.read(b))!=-1)d.update(b,0,n);}return d.digest();
 }
 static String old(File a,File b)throws Exception{
  Map<String,String> x,y;
  try(FileInputStream in=new FileInputStream(a)){x=ZipCompareReference069.index(in.getChannel());}
  try(FileInputStream in=new FileInputStream(b)){y=ZipCompareReference069.index(in.getChannel());}
  return ZipCompareReference069.report(x,y);
 }
 static String fresh(File a,File b)throws Exception{
  ZipCompare058.Comparison c;
  try(FileInputStream in=new FileInputStream(a)){c=new ZipCompare058.Comparison(in.getChannel());}
  try(FileInputStream in=new FileInputStream(b)){return c.compare(in.getChannel());}
 }
 static void held(File a,File b,boolean stream)throws Exception{
  try{if(stream)fresh(a,b);else old(a,b);throw new AssertionError("invalid accepted "+b.getName());}catch(IOException|IllegalArgumentException expected){}
 }
 public static void main(String[] args)throws Exception{
  File root=new File(args[0]),a=new File(root,"old.zip"),b=new File(root,"new.zip");byte[] ha=hash(a),hb=hash(b);
  String reference=old(a,b);yes(reference.equals(fresh(a,b)),"exact large report");
  File smallA=new File(root,"small-old.zip"),smallB=new File(root,"small-new.zip");yes(old(smallA,smallB).equals(fresh(smallA,smallB)),"small Unicode/trailing-directory/comment parity");
  yes(reference.contains("dodane 1500, usunięte 1500, zmienione 870, zgodne rozmiarem i CRC-32 15631"),"counts");
  yes(reference.split("lista skrócona",-1).length==4,"bounded sample exact");
  long[] oa=new long[3],na=new long[3],ot=new long[3],nt=new long[3];
  for(int i=0;i<3;i++){
   long x=allocated(),t=System.nanoTime();String left=old(a,b);ot[i]=System.nanoTime()-t;oa[i]=allocated()-x;
   x=allocated();t=System.nanoTime();String right=fresh(a,b);nt[i]=System.nanoTime()-t;na[i]=allocated()-x;
   yes(reference.equals(left)&&left.equals(right),"sample and count parity");
  }
  long o=median(oa),n=median(na);
  yes(o>n+12*1024*1024&&o>1.3*n,"allocation saving");
  for(String name:new String[]{"traversal","duplicate","directoryduplicate","emptycomponent","backslash","control","encrypted","method","symlink","badlength","badutf8","truncated"}){
   File invalid=new File(root,name+".zip");byte[] expected=hash(invalid);held(a,invalid,false);held(a,invalid,true);yes(Arrays.equals(expected,hash(invalid)),"invalid unchanged");
  }
  yes(Arrays.equals(ha,hash(a))&&Arrays.equals(hb,hash(b)),"source unchanged");
  System.out.println("ZIP compare069 ART actual pair="+a.length()+"+"+b.length()+" old_alloc="+o+" new_alloc="+n+" old_ns="+median(ot)+" new_ns="+median(nt)+" exact counts, first8 samples, 12 invalid held and source unchanged PASS");
 }
}
