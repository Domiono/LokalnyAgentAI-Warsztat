package pl.localagent.ai;
import java.io.*;
import java.util.*;
import java.nio.*;
import java.nio.charset.*;
import android.os.Debug;
public final class TestCrashScan069{
 static void yes(boolean v,String m){if(!v)throw new AssertionError(m);}
 static long allocated(){return Long.parseLong(Debug.getRuntimeStat("art.gc.bytes-allocated"));}
 static long median(long[] values){Arrays.sort(values);return values[values.length/2];}
 static byte[] hash(File file)throws Exception{
  java.security.MessageDigest d=java.security.MessageDigest.getInstance("SHA-256");byte[] b=new byte[65536];int n;
  try(InputStream in=new FileInputStream(file)){while((n=in.read(b))!=-1)d.update(b,0,n);}return d.digest();
 }
 static String read(File file)throws Exception{
  // Exactly the production Activity's bounded input and strictText decode.
  try(InputStream in=new FileInputStream(file)){return StandardCharsets.UTF_8.newDecoder().decode(ByteBuffer.wrap(ArtifactPhoto.readBounded(in,2*1024*1024))).toString();}
 }
 static String ids(int[] counts){
  ArrayList<Integer> found=new ArrayList<>();for(int i=0;i<counts.length;i++)if(counts[i]>0)found.add(i);return found.toString();
 }
 static String old(File a,File b)throws Exception{
  String first=read(a),second=read(b);
  return CrashCompareReference069.report(first,second)+"\n"+ids(CrashCompareReference069.scan(second).counts);
 }
 static String fresh(File a,File b)throws Exception{
  CrashCompare062.Scan first=CrashCompare062.scan(read(a)),second=CrashCompare062.scan(read(b));
  return CrashCompare062.report(first,second)+"\n"+ids(second.counts);
 }
 static void held(File a,File b,boolean optimized)throws Exception{
  try{if(optimized)fresh(a,b);else old(a,b);throw new AssertionError("invalid accepted "+b.getName());}catch(IOException|IllegalArgumentException expected){}
 }
 static void fuzz()throws Exception{
  String[] words={"SIGSEGV","sIgSeGv","_SIGSEGV","éSIGSEGV","SIGSEGV9","SIGABRT","out of memory","ANR in","x","","Parse Error","VK_ERROR_DEVICE_LOST","GL_OUT_OF_MEMORY","FileNotFoundException"};
  String[] breaks={"\r","\n","\r\n","\u000B","\f","\u001c","\u001d","\u001e","\u0085","\u2028","\u2029"," ","","_"};
  Random rng=new Random(69062);
  for(int n=0;n<500;n++){
   StringBuilder b=new StringBuilder();int count=rng.nextInt(20);
   for(int i=0;i<count;i++)b.append(words[rng.nextInt(words.length)]).append(breaks[rng.nextInt(breaks.length)]);
   String text=b.toString();CrashCompareReference069.Scan x=CrashCompareReference069.scan(text);CrashCompare062.Scan y=CrashCompare062.scan(text);
   yes(x.rows==y.rows&&Arrays.equals(x.counts,y.counts)&&x.lines.equals(y.lines),"Unicode boundary parity");
  }
 }
 public static void main(String[] args)throws Exception{
  File root=new File(args[0]),a=new File(root,"old.log"),b=new File(root,"new.log"),empty=new File(root,"empty.log");
  byte[] ha=hash(a),hb=hash(b);System.out.println("ART crashscan boundary parity start");fuzz();System.out.println("ART crashscan full reference start");String reference=old(a,b);
  System.out.println("ART crashscan full corrected scan start");yes(reference.equals(fresh(a,b)),"exact large report and category ids");
  yes(reference.contains("pierwszy log 90000 wierszy, drugi 90000 wierszy")&&reference.endsWith("[0, 1, 2, 3, 4, 5]"),"expected count/ids");
  long[] oa=new long[3],na=new long[3],ot=new long[3],nt=new long[3];
  for(int i=0;i<3;i++){
   System.out.println("ART crashscan full measurement "+i+" old");long x=allocated(),t=System.nanoTime();String left=old(a,b);ot[i]=System.nanoTime()-t;oa[i]=allocated()-x;
   System.out.println("ART crashscan full measurement "+i+" corrected");x=allocated();t=System.nanoTime();String right=fresh(a,b);nt[i]=System.nanoTime()-t;na[i]=allocated()-x;
   yes(reference.equals(left)&&left.equals(right),"exact result");
  }
  long o=median(oa),n=median(na);
  yes(o>n+20*1024*1024&&o>1.5*n,"allocation saving");
  System.out.println("ART crashscan exact special/invalid source checks");
  for(String name:new String[]{"mixed","empty","blank","control"}){
   File valid=new File(root,name+".log");yes(old(empty,valid).equals(fresh(empty,valid)),"special valid parity "+name);
  }
  for(String name:new String[]{"key","binary","badutf8","many","large"}){
   File invalid=new File(root,name+".log");byte[] expected=hash(invalid);held(empty,invalid,false);held(empty,invalid,true);yes(Arrays.equals(expected,hash(invalid)),"invalid unchanged");
  }
  yes(Arrays.equals(ha,hash(a))&&Arrays.equals(hb,hash(b)),"source unchanged");
  System.out.println("Crash scan069 ART actual pair="+a.length()+"+"+b.length()+" old_alloc="+o+" new_alloc="+n+" old_ns="+median(ot)+" new_ns="+median(nt)+" exact report and category IDs; 500 boundaries; 5 invalid held and source unchanged PASS");
 }
}
