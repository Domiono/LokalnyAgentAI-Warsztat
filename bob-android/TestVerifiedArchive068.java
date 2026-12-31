package pl.localagent.ai;
import java.io.*;
import java.util.*;
import java.security.MessageDigest;
public class TestVerifiedArchive068{
 static void need(boolean b){if(!b)throw new AssertionError();}
 static String hash(byte[] d)throws Exception{StringBuilder s=new StringBuilder();for(byte b:MessageDigest.getInstance("SHA-256").digest(d))s.append(String.format(Locale.ROOT,"%02x",b&255));return s.toString();}
 static void bad(ArchiveStream066.OpenIn r,File source,long cap,File dest)throws Exception{
  try{ArchiveStream066.verifiedExport(source,cap,()->new FileOutputStream(dest),r);throw new AssertionError("Corrupt export accepted");}catch(IOException ok){}
 }
 public static void main(String[] args)throws Exception{
  byte[] bytes=new byte[7340032];new Random(68).nextBytes(bytes);long cap=8388608;File dir=new File(System.getProperty("java.io.tmpdir"),"bob-verify-archive-068-"+System.nanoTime());need(dir.mkdir());File source=new File(dir,hash(bytes)+".zip"),dest=new File(dir,"target.zip");
  try{
   try(FileOutputStream out=new FileOutputStream(source)){out.write(bytes);}
   final int[] maximum={0},opens={0};
   ArchiveStream066.verifiedExport(source,cap,()->{opens[0]++;return new FileOutputStream(dest);},()->new FilterInputStream(new FileInputStream(dest)){public int read(byte[] b,int off,int len)throws IOException{maximum[0]=Math.max(maximum[0],b.length);return super.read(b,off,len);}});
   need(opens[0]==1&&maximum[0]==8192&&Arrays.equals(bytes,java.nio.file.Files.readAllBytes(dest.toPath())));
   bad(()->new ByteArrayInputStream(new byte[bytes.length]),source,cap,dest);
   bad(()->new ByteArrayInputStream(Arrays.copyOf(bytes,bytes.length-1)),source,cap,dest);
   bad(()->new ByteArrayInputStream(Arrays.copyOf(bytes,bytes.length+1)),source,cap,dest);
   // Wrong source digest must never open the selected target.
   bytes[0]^=1;try(FileOutputStream out=new FileOutputStream(source)){out.write(bytes);}
   try{ArchiveStream066.verifiedExport(source,cap,()->{opens[0]++;return new FileOutputStream(dest);},()->new FileInputStream(dest));throw new AssertionError("Changed source accepted");}catch(IOException ok){}
   need(opens[0]==1);
   System.out.println("PASS real 7 MiB content-addressed export, exact destination reread, 8 KiB buffer, changed/short/long/digest mismatch held; corrupt source before target open");
  }finally{source.delete();dest.delete();dir.delete();}
 }
}
