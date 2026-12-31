package pl.localagent.ai;
import java.io.*;
import java.util.*;
import java.nio.file.*;
import android.os.Debug;

/** Actual native ChatMedia.save same private file verification allocation. */
public final class TestPreviewPersist069{
 static void yes(boolean value,String what){if(!value)throw new AssertionError(what);}
 static long allocated(){return Long.parseLong(Debug.getRuntimeStat("art.gc.bytes-allocated"));}
 static long median(long[] values){Arrays.sort(values);return values[values.length/2];}
 static String oldSaveExisting(File directory,byte[] png)throws Exception{
  // Exact old existing-file path: shape/sha validation and prior full read.
  byte[] sig={(byte)137,80,78,71,13,10,26,10};for(int i=0;i<8;i++)if(png[i]!=sig[i])throw new IOException("invalid");
  if(!new String(png,12,4,java.nio.charset.StandardCharsets.US_ASCII).equals("IHDR"))throw new IOException("invalid");
  int w=java.nio.ByteBuffer.wrap(png,16,4).getInt(),h=java.nio.ByteBuffer.wrap(png,20,4).getInt();if(w<1||h<1||w>2048||h>2048)throw new IOException("invalid");
  String name=ArtifactPhoto.sha(png)+".png";File file=new File(directory,name);yes(file.isFile(),"expected saved file");
  byte[] cached=Files.readAllBytes(file.toPath());if(!java.util.Arrays.equals(cached,png))throw new IOException("invalid");return name;
 }
 public static void main(String[] args)throws Exception{
  File directory=new File(args[0]);yes(directory.mkdir(),"private disposable dir");
  int n=1024;byte[] pixels=new byte[n*n*3];new Random(69).nextBytes(pixels);byte[] png=MaterialEngine.png(n,pixels,3);pixels=null;
  String name=ChatMedia.save(directory,png);File file=new File(directory,name);long mtime=file.lastModified();yes(Arrays.equals(Files.readAllBytes(file.toPath()),png),"new exact");
  yes(name.equals(oldSaveExisting(directory,png))&&name.equals(ChatMedia.save(directory,png)),"warm old/new");
  long[] oa=new long[5],na=new long[5],ot=new long[5],nt=new long[5];
  for(int i=0;i<5;i++){
   long a=allocated(),t=System.nanoTime();yes(name.equals(oldSaveExisting(directory,png)),"old");ot[i]=System.nanoTime()-t;oa[i]=allocated()-a;
   a=allocated();t=System.nanoTime();yes(name.equals(ChatMedia.save(directory,png)),"new");nt[i]=System.nanoTime()-t;na[i]=allocated()-a;
  }
  long o=median(oa),nw=median(na);yes(o>nw+2*1024*1024,"allocation saving");
  yes(mtime==file.lastModified(),"existing preview untouched");yes(Arrays.equals(Files.readAllBytes(file.toPath()),png),"bytes equal");
  byte[] mutated=png.clone();mutated[50]^=1;Files.write(file.toPath(),mutated);file.setLastModified(mtime);
  try{ChatMedia.save(directory,png);throw new AssertionError("same length corruption accepted");}catch(IOException expected){}
  yes(Arrays.equals(Files.readAllBytes(file.toPath()),mutated),"tampered source not overwritten");
  try{oldSaveExisting(directory,png);throw new AssertionError("old accepted corruption");}catch(IOException expected){}
  yes(file.delete(),"remove synthetic");yes(name.equals(ChatMedia.save(directory,png)),"fresh restore");
  yes(Arrays.equals(Files.readAllBytes(file.toPath()),png),"restored exact");
  yes(directory.list().length==1,"no temp leak");
  System.out.println("PreviewPersist069 actual source_bytes="+png.length+" old_alloc="+o+" new_alloc="+nw+" old_ns="+median(ot)+" new_ns="+median(nt)+" exact bytes, same-size same-mtime mutation held, fresh restore PASS");
 }
}
