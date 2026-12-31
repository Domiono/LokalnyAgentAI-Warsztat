package pl.localagent.ai;
import java.io.*;
import java.util.*;
import java.nio.file.Files;
import android.os.Debug;
public final class TestWebpStream069{
 static void yes(boolean v,String m){if(!v)throw new AssertionError(m);}
 static long allocated(){return Long.parseLong(Debug.getRuntimeStat("art.gc.bytes-allocated"));}
 static long median(long[] x){Arrays.sort(x);return x[x.length/2];}
 static final class Bounded extends FilterInputStream{
  long consumed;int max;
  Bounded(InputStream in,int max){super(in);this.max=max;}
  @Override public int read(byte[] b,int at,int n)throws IOException{yes(n<=65536,"bounded stream read");int got=super.read(b,at,Math.min(n,max));if(got>0)consumed+=got;return got;}
  @Override public int read()throws IOException{int r=super.read();if(r>=0)consumed++;return r;}
  @Override public long skip(long n){throw new AssertionError("no metadata seek/skip");}
 }
 static String old(File f)throws Exception{try(InputStream in=new FileInputStream(f)){return WebpStreamReference069.report(ArtifactPhoto.readBounded(in,WebpInfo059.LIMIT));}}
 static String fresh(File f,int max)throws Exception{try(Bounded in=new Bounded(new FileInputStream(f),max)){String r=WebpInfo059.report(in);yes(in.consumed==f.length(),"every actual source byte consumed");return r;}}
 static void held(File f,int mode)throws Exception{
  try{if(mode==0)old(f);else if(mode==1)fresh(f,7);else WebpInfo059.report(Files.readAllBytes(f.toPath()));throw new AssertionError("invalid accepted "+f);}
  catch(IOException|IllegalArgumentException expected){}
 }
 static byte[] hash(File f)throws Exception{java.security.MessageDigest d=java.security.MessageDigest.getInstance("SHA-256");byte[] b=new byte[65536];int n;try(InputStream in=new FileInputStream(f)){while((n=in.read(b))!=-1)d.update(b,0,n);}return d.digest();}
 public static void main(String[] args)throws Exception{
  File root=new File(args[0]),large=new File(root,"large.webp");Map<File,byte[]> marks=new HashMap<>();
  Set<String> good=new HashSet<>(Arrays.asList("large.webp","lossy.webp","alpha.webp","animated.webp"));
  for(File f:root.listFiles()){marks.put(f,hash(f));if(good.contains(f.getName())){String expected=old(f);yes(expected.equals(fresh(f,7))&&expected.equals(WebpInfo059.report(Files.readAllBytes(f.toPath()))),"exact metadata "+f);}else for(int mode=0;mode<3;mode++)held(f,mode);}
  long[] oa=new long[3],na=new long[3],ot=new long[3],nt=new long[3];String report=old(large);
  for(int i=0;i<3;i++){long a=allocated(),t=System.nanoTime();String left=old(large);ot[i]=System.nanoTime()-t;oa[i]=allocated()-a;a=allocated();t=System.nanoTime();String right=fresh(large,65536);nt[i]=System.nanoTime()-t;na[i]=allocated()-a;yes(report.equals(left)&&left.equals(right),"exact report");}
  long o=median(oa),n=median(na);yes(o>n+6*1024*1024,"allocation saving");
  for(Map.Entry<File,byte[]> e:marks.entrySet())yes(Arrays.equals(e.getValue(),hash(e.getKey())),"source unchanged");
  System.out.println("WebP stream069 actual bytes="+large.length()+" old_alloc="+o+" new_alloc="+n+" old_ns="+median(ot)+" new_ns="+median(nt)+"; exact 4 accepted metadata/9 invalid held, short read and actual EOF, original bytes unchanged PASS");
 }
}
