package pl.localagent.ai;
import java.io.*;
import java.util.*;
import java.nio.file.Files;
import android.graphics.Bitmap;
public final class TestImageDiffCompact069 {
 static void yes(boolean v,String m){if(!v)throw new AssertionError(m);}
 static byte[] read(File root,String name)throws Exception{return Files.readAllBytes(new File(root,name).toPath());}
 static final class Peak implements ImageDiff055.Allocation {
  long peak;final Map<String,Long> phases=new LinkedHashMap<>();
  public void sample(String name,long bitmaps,long arrays){long n=bitmaps+arrays;phases.put(name,n);peak=Math.max(peak,n);}
 }
 static void mask(byte[] png,byte[] rgb)throws Exception{
  Bitmap b=ImagePalette055.decodeOpaque(png);
  try{int w=b.getWidth(),h=b.getHeight();yes(w==1024&&h==1024&&rgb.length==w*h*3,"shape");int[] row=new int[w];
   for(int y=0;y<h;y++){b.getPixels(row,0,w,0,y,w,1);for(int x=0;x<w;x++){int i=(y*w+x)*3,c=0xff000000|((rgb[i]&255)<<16)|((rgb[i+1]&255)<<8)|(rgb[i+2]&255);yes(c==row[x],"actual mask pixel");}}
  }finally{b.recycle();}
 }
 static void held(byte[] a,byte[] b,boolean opt)throws Exception{
  try{if(opt)ImageDiff055.compare(a,b);else ImageDiffReference069.compare(a,b,null);throw new AssertionError("invalid accepted");}
  catch(IOException expected){}
 }
 public static void main(String[] args)throws Exception{
  File root=new File(args[0]);Map<File,byte[]> digests=new HashMap<>();
  for(File f:root.listFiles())digests.put(f,java.security.MessageDigest.getInstance("SHA-256").digest(Files.readAllBytes(f.toPath())));
  byte[] a=read(root,"a.png"),b=read(root,"b.png"),expected=read(root,"mask.rgb");
  Peak old=new Peak(),fresh=new Peak();
  long t=System.nanoTime();ImageDiffReference069.Result r=ImageDiffReference069.compare(a,b,old);long oldTime=System.nanoTime()-t;
  t=System.nanoTime();ImageDiff055.Result n=ImageDiff055.compare(a,b,fresh);long newTime=System.nanoTime()-t;
  yes(r.text.equals(n.text),"report exact");mask(r.data,expected);mask(n.data,expected);
  // PNG byte representations need not match if the lossless compressor differs.
  yes(old.peak>fresh.peak+7*1024*1024,"real live bitmap pixel allocations + int array lengths");
  yes(fresh.phases.get("verify")<fresh.phases.get("compare"),"inputs recycled before verification");
  for(String p:new String[]{"other.png","oversized.png","alpha.png","broken.png"})for(boolean opt:new boolean[]{false,true})held(a,read(root,p),opt);
  byte[] zero=new byte[expected.length];mask(ImageDiff055.compare(a,a).data,zero);
  for(Map.Entry<File,byte[]> e:digests.entrySet())yes(Arrays.equals(e.getValue(),java.security.MessageDigest.getInstance("SHA-256").digest(Files.readAllBytes(e.getKey().toPath()))),"unchanged original");
  System.out.println("Image diff compact069 real Android Bitmap.getAllocationByteCount/int array lengths phase old="+old.phases+" new="+fresh.phases+" peak "+old.peak+" -> "+fresh.peak+"; old_ns="+oldTime+" new_ns="+newTime+" PNG exact bytes="+Arrays.equals(r.data,n.data)+"; all 1,048,576 mask pixels/report exact, invalid held, originals unchanged PASS");
 }
}
