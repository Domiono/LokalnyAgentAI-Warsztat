package pl.localagent.ai;
import java.io.*;
import java.nio.file.*;
import java.security.*;
import java.util.*;
import android.graphics.Bitmap;
import android.graphics.BitmapFactory;
import org.json.*;

/** Actual ART square control, old source exactly renamed in disposable APK; no product injection. */
public final class BaselineSquare074 {
 static String sha(byte[] b)throws Exception{StringBuilder out=new StringBuilder();for(byte v:MessageDigest.getInstance("SHA-256").digest(b))out.append(String.format(Locale.ROOT,"%02x",v&255));return out.toString();}
 public static void main(String[] args)throws Exception{
  File in=new File(args[0]),dir=new File(args[1]);if(!dir.mkdir())throw new IOException("scratch exists");
  byte[] raw=Files.readAllBytes(in.toPath());String source=sha(raw);
  if(!source.equals("8848a1bd75bf7fd5f1b4bb19f1e1c39c087fc764f4fdd13f673afb7445951fd7"))throw new IOException("wrong square source");
  BitmapFactory.Options opts=new BitmapFactory.Options();opts.inPreferredConfig=Bitmap.Config.ARGB_8888;
  Bitmap b=BitmapFactory.decodeFile(in.getAbsolutePath(),opts);if(b==null||b.getWidth()!=384||b.getHeight()!=384)throw new IOException("wrong square bitmap");
  byte[] rgb;try{rgb=BitmapRgb065.opaque(b);}finally{b.recycle();}
  File old=new File(dir,"old"),now=new File(dir,"new");
  PhotoMaterialEngineBaseline074.write(old,384,384,rgb,256,.8,1.5,source);PhotoMaterialEngine.write(now,384,384,rgb,256,.8,1.5,source);
  JSONObject result=new JSONObject().put("source_sha256",source);JSONObject maps=new JSONObject();
  for(String n:new String[]{"basecolor.png","normal.png","roughness.png","height.png","report.json"}){
   byte[] a=Files.readAllBytes(new File(old,n).toPath()),c=Files.readAllBytes(new File(now,n).toPath());
   if(!Arrays.equals(a,c))throw new AssertionError("square byte parity "+n);
   maps.put(n,sha(a));
  }
  if(!source.equals(sha(Files.readAllBytes(in.toPath()))))throw new AssertionError("source changed");
  System.out.println("PASS_ART_SQUARE074 "+result.put("map_file_sha256",maps).toString());
 }
}
