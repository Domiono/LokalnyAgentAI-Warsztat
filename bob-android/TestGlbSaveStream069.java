package pl.localagent.ai;
import java.io.*;
import java.util.*;
import java.nio.file.Files;
import android.os.Debug;

/** Actual ART old ZIP+GLB+save allocations vs streaming verified staged GLB. */
public final class TestGlbSaveStream069 {
 static void yes(boolean value,String what){if(!value)throw new AssertionError(what);}
 static long allocated(){return Long.parseLong(Debug.getRuntimeStat("art.gc.bytes-allocated"));}
 static long median(long[] v){Arrays.sort(v);return v[v.length/2];}
 static byte[] read(File file)throws Exception{return Files.readAllBytes(file.toPath());}
 static String name(File root,String file)throws Exception{return new String(read(new File(root,file)),java.nio.charset.StandardCharsets.US_ASCII);}
 static GlbScene060.Metrics old(File cache,File src,File dst)throws Exception{
  byte[] archive;try(InputStream in=new FileInputStream(src)){archive=ArtifactPhoto.readBounded(in,ArtifactPhoto.MAX_ZIP);}
  yes(src.getName().equals(ArtifactPhoto.sha(archive)+".zip"),"old source SHA");
  ProjectModelSave064.Result r=ProjectModelSave064.extract(cache,archive);
  yes(VerifiedSave049.writeVerified(r.raw,()->new FileOutputStream(dst),()->{try(InputStream in=new FileInputStream(dst)){return ArtifactPhoto.readBounded(in,ProjectModelSave064.LIMIT);}}),"old verified save");
  return r.metrics;
 }
 static GlbScene060.Metrics fresh(File cache,File src,File dst)throws Exception{
  try(ProjectModelSaveStream069.Staged r=ProjectModelSaveStream069.extract(cache,src)){
   r.writeVerified(()->new FileOutputStream(dst),()->new FileInputStream(dst));return r.metrics;
  }
 }
 static void metrics(GlbScene060.Metrics a,GlbScene060.Metrics b){
  yes(a.bytes==b.bytes&&a.triangles==b.triangles&&a.instances==b.instances&&a.primitives==b.primitives&&a.positions==b.positions&&a.triangleModes==b.triangleModes&&Arrays.equals(a.dims,b.dims)&&Arrays.equals(a.lo,b.lo)&&Arrays.equals(a.hi,b.hi),"metrics exact");
 }
 public static void main(String[] args)throws Exception{
  File root=new File(args[0]),cache=new File(root,"cache");yes(cache.mkdir(),"cache");
  File source=new File(root,name(root,"archive-name.txt")),expected=new File(root,"expected.glb"),a=new File(root,"old.glb"),b=new File(root,"new.glb");
  String sourceSha=ArtifactPhoto.sha(read(source));metrics(old(cache,source,a),fresh(cache,source,b));
  long[] oa=new long[3],na=new long[3],ot=new long[3],nt=new long[3];
  for(int i=0;i<3;i++){yes(a.delete()&&b.delete(),"fresh destination");
   long alloc=allocated(),t=System.nanoTime();GlbScene060.Metrics before=old(cache,source,a);ot[i]=System.nanoTime()-t;oa[i]=allocated()-alloc;
   alloc=allocated();t=System.nanoTime();GlbScene060.Metrics after=fresh(cache,source,b);nt[i]=System.nanoTime()-t;na[i]=allocated()-alloc;
   metrics(before,after);byte[] reference=read(expected);yes(Arrays.equals(reference,read(a))&&Arrays.equals(reference,read(b)),"exact source bytes");
  }
  long o=median(oa),n=median(na);yes(o>n+16*1024*1024,"allocation saving");
  yes(cache.list().length==0,"normal temp cleanup");
  for(File invalid:new File[]{new File(root,"wrong/"+source.getName()),new File(root,name(root,"bad-name.txt"))}){
   try(ProjectModelSaveStream069.Staged r=ProjectModelSaveStream069.extract(cache,invalid)){throw new AssertionError("invalid accepted");}catch(IOException held){}
   yes(cache.list().length==0,"bad temp cleanup");
  }
  File wrongDest=new File(root,"wrong.glb");
  try(ProjectModelSaveStream069.Staged r=ProjectModelSaveStream069.extract(cache,source)){
   try{r.writeVerified(()->new FileOutputStream(wrongDest),()->{
    try(RandomAccessFile f=new RandomAccessFile(wrongDest,"rw")){f.seek(40);int x=f.read();f.seek(40);f.write(x^1);}
    return new FileInputStream(wrongDest);
   });throw new AssertionError("bad readback accepted");}catch(IOException held){}
  }
  yes(cache.list().length==0,"failed verify cleanup");yes(ArtifactPhoto.sha(read(source)).equals(sourceSha),"source ZIP unchanged");
  System.out.println("GLB save stream069 native archive="+source.length()+" model="+expected.length()+" old_alloc="+o+" new_alloc="+n+" old_ns="+median(ot)+" new_ns="+median(nt)+" exact metrics/source/destination + invalid archives/readback held and temp cleaned PASS");
 }
}
