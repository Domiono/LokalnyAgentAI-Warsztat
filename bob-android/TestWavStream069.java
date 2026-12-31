package pl.localagent.ai;
import java.io.*;
import java.util.*;
import android.os.Debug;
public final class TestWavStream069{
 static void yes(boolean value,String what){if(!value)throw new AssertionError(what);}
 static long allocated(){return Long.parseLong(Debug.getRuntimeStat("art.gc.bytes-allocated"));}
 static long median(long[] v){Arrays.sort(v);return v[v.length/2];}
 static String report(File file,boolean stream)throws Exception{
  try(InputStream in=new FileInputStream(file)){return stream?WavCheck055.reportStream(in):WavCheck055.report(ArtifactPhoto.readBounded(in,WavCheck055.LIMIT));}
 }
 static void held(File file,boolean stream)throws Exception{
  try{report(file,stream);throw new AssertionError("invalid accepted "+file.getName());}catch(IllegalArgumentException|IOException expected){}
 }
 static byte[] hash(File file)throws Exception{
  java.security.MessageDigest d=java.security.MessageDigest.getInstance("SHA-256");byte[] b=new byte[65536];int n;
  try(InputStream in=new FileInputStream(file)){while((n=in.read(b))!=-1)d.update(b,0,n);}return d.digest();
 }
 public static void main(String[] args)throws Exception{
  File root=new File(args[0]),large=new File(root,"large.wav");
  byte[] before=hash(large);String reference=report(large,false);yes(reference.equals(report(large,true)),"large parity");
  File mono=new File(root,"mono.wav");yes(report(mono,false).equals(report(mono,true)),"mono parity");
  for(String name:new String[]{"truncated","trailing","duplicate","badlength","badfmt","oddpcm","beforefmt"}){
   held(new File(root,name+".wav"),false);held(new File(root,name+".wav"),true);
  }
  long[] oa=new long[3],na=new long[3],ot=new long[3],nt=new long[3];
  for(int i=0;i<3;i++){
   long a=allocated(),t=System.nanoTime();String x=report(large,false);ot[i]=System.nanoTime()-t;oa[i]=allocated()-a;
   a=allocated();t=System.nanoTime();String y=report(large,true);nt[i]=System.nanoTime()-t;na[i]=allocated()-a;
   yes(x.equals(reference)&&x.equals(y),"exact cumulative report");
  }
  long o=median(oa),n=median(na);
  yes(o>n+12*1024*1024,"runtime allocation saving");yes(Arrays.equals(before,hash(large)),"original WAV unchanged");
  System.out.println("WAV069 ART actual bytes="+large.length()+" allocated_old="+o+" allocated_new="+n+" time_ns_old="+median(ot)+" time_ns_new="+median(nt)+" seven invalid held; exact report "+reference);
 }
}
