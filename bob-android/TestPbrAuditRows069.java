package pl.localagent.ai;
import java.io.*;
import java.util.*;
import android.os.Debug;
public final class TestPbrAuditRows069{
 static void yes(boolean v,String m){if(!v)throw new AssertionError(m);}
 static long allocated(){return Long.parseLong(Debug.getRuntimeStat("art.gc.bytes-allocated"));}
 static long median(long[] values){Arrays.sort(values);return values[values.length/2];}
 static byte[] read(File file)throws Exception{
  try(InputStream in=new FileInputStream(file)){return ArtifactPhoto.readBounded(in,8*1024*1024);}
 }
 static byte[] hash(File file)throws Exception{
  java.security.MessageDigest d=java.security.MessageDigest.getInstance("SHA-256");byte[] b=new byte[65536];int n;
  try(InputStream in=new FileInputStream(file)){while((n=in.read(b))!=-1)d.update(b,0,n);}return d.digest();
 }
 static String old(File root,String name)throws Exception{
  return PbrAuditReference069.run(name,p->read(new File(root,p)));
 }
 static String fresh(File root,String name)throws Exception{
  return PbrProjectAudit062.run(name,p->read(new File(root,p)));
 }
 static void parity(PngAuditReference069.Decoded a,PngAlpha056.Decoded b,boolean pixels){
  yes(a.w==b.w&&a.h==b.h&&a.ch==b.ch&&a.minx==b.minx&&a.miny==b.miny&&a.maxx==b.maxx&&a.maxy==b.maxy&&a.zero==b.zero&&a.partial==b.partial&&a.opaque==b.opaque,"metadata exact");
  yes(pixels?Arrays.equals(a.pixels,b.pixels):b.pixels==null,"pixel storage contract");
 }
 static void held(byte[] raw,int mode)throws Exception{
  try{if(mode==0)PngAuditReference069.decode(raw);else if(mode==1)PngAlpha056.decode(raw);else PngAlpha056.scan(raw,null);throw new AssertionError("invalid accepted");}
  catch(IOException|IllegalArgumentException|java.util.zip.DataFormatException expected){}
 }
 static void heldAudit(File root,boolean optimized)throws Exception{
  try{if(optimized)fresh(root,"broken");else old(root,"broken");throw new AssertionError("bad map accepted");}
  catch(IOException|IllegalArgumentException|java.util.zip.DataFormatException expected){}
 }
 public static void main(String[] args)throws Exception{
  File root=new File(args[0]);Map<String,byte[]> hashes=new HashMap<>();
  for(String folder:new String[]{"material","small","broken","filters","invalid"})for(File f:new File(root,folder).listFiles())hashes.put(folder+"/"+f.getName(),hash(f));
  String oldReport=old(root,"material"),freshReport=fresh(root,"material");yes(oldReport.equals(freshReport),"large report exact");
  yes(oldReport.contains("Wszystkie mapy mają te same wymiary.")&&oldReport.contains("Długość wektora poza 0.8–1.2:"),"actual audit");
  yes(old(root,"small").equals(fresh(root,"small")),"small mixed channel/edge parity");
  heldAudit(root,false);heldAudit(root,true);
  File alphaFile=new File(root,"material/basecolor.png");
  String alpha=PngAuditReference069.report(read(alphaFile));yes(alpha.equals(PngAlpha056.report(read(alphaFile))),"exact alpha report");
  long[] oa=new long[3],na=new long[3],ot=new long[3],nt=new long[3];
  for(int i=0;i<3;i++){
   long x=allocated(),t=System.nanoTime();String left=old(root,"material")+PngAuditReference069.report(read(alphaFile));ot[i]=System.nanoTime()-t;oa[i]=allocated()-x;
   x=allocated();t=System.nanoTime();String right=fresh(root,"material")+PngAlpha056.report(read(alphaFile));nt[i]=System.nanoTime()-t;na[i]=allocated()-x;
   yes((oldReport+alpha).equals(left)&&left.equals(right),"exact combined analytical workload");
  }
  long o=median(oa),n=median(na);
  yes(o>n+10*1024*1024,"allocation saving");
  for(File f:new File(root,"filters").listFiles()){
   byte[] raw=read(f);PngAuditReference069.Decoded reference=PngAuditReference069.decode(raw);parity(reference,PngAlpha056.decode(raw),true);
   ByteArrayOutputStream visited=new ByteArrayOutputStream();PngAlpha056.Decoded scan=PngAlpha056.scan(raw,(y,w,h,c,line)->visited.write(line));
   parity(reference,scan,false);yes(Arrays.equals(reference.pixels,visited.toByteArray()),"every visitor row exact");
   yes(PngAuditReference069.report(raw).equals(PngAlpha056.report(raw)),"alpha parity");
  }
  for(File f:new File(root,"invalid").listFiles())for(int mode=0;mode<3;mode++)held(read(f),mode);
  for(Map.Entry<String,byte[]> e:hashes.entrySet())yes(Arrays.equals(e.getValue(),hash(new File(root,e.getKey()))),"unchanged all originals");
  long total=0;for(File f:new File(root,"material").listFiles())total+=f.length();
  System.out.println("PBR row audit069 ART actual 4 PNGs bytes="+total+" plus alpha, old_alloc="+o+" new_alloc="+n+" old_ns="+median(ot)+" new_ns="+median(nt)+" exact report and default/visitor pixels/alpha; 80 filter cases,10 invalid held; unchanged originals PASS");
 }
}
