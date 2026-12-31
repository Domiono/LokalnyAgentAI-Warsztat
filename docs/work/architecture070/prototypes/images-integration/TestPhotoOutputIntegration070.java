package pl.localagent.ai;
import java.io.*;
import java.util.*;
import java.util.zip.*;
import java.nio.charset.StandardCharsets;
import org.json.JSONObject;
final class TestPhotoOutputIntegration070 {
 static void need(boolean b,String m){if(!b)throw new AssertionError(m);}
 static byte[] read(File f)throws Exception{try(InputStream in=new FileInputStream(f)){return ArtifactPhoto.readBounded(in,ArtifactPhoto.MAX_PNG);}}
 static byte[] archive(byte[] png,String digest,boolean extra)throws Exception{
  ByteArrayOutputStream out=new ByteArrayOutputStream();try(ZipOutputStream z=new ZipOutputStream(out)){
   z.putNextEntry(new ZipEntry("image.png"));z.write(png);z.closeEntry();
   z.putNextEntry(new ZipEntry("report.json"));z.write(new JSONObject().put("sha256",digest).toString().getBytes(StandardCharsets.UTF_8));z.closeEntry();
   if(extra){z.putNextEntry(new ZipEntry("extra.txt"));z.write(1);z.closeEntry();}
  }return out.toByteArray();
 }
 static boolean accept(byte[] zip,boolean strict){try{ArtifactPhoto.extract(zip,strict);return true;}catch(Exception e){return false;}}
 public static void main(String[] args)throws Exception{
  need(!ArtifactPhoto.STRICT_OUTPUT070,"default HOLD changed");
  File root=new File(args[0]);String[] cases={"truncated","crc_bad","wrong_dimensions","invalid_deflate","empty_idat","transparent","partial_alpha","constant_rgb","trailing_bytes","gray_profile"};
  for(String name:new String[]{"valid_rgb","valid_rgba"}){
   byte[] png=read(new File(root,name+".png"));String h=ArtifactPhoto.sha(png);byte[] zip=archive(png,h,false);
   need(Arrays.equals(ArtifactPhoto.extract(zip),png),"legacy exact");need(Arrays.equals(ArtifactPhoto.extract(zip,true),png),"strict exact");
   need(!accept(archive(png,"0".repeat(64),false),true)&&!accept(archive(png,"0".repeat(64),false),false),"report tamper");
   need(!accept(archive(png,h,true),true)&&!accept(archive(png,h,true),false),"extra archive member");
   need(ArtifactPhoto.sha(png).equals(h),"source mutated");
   System.out.println("PASS "+name+" strict exact original bytes; bad report and extra entry held");
  }
  int legacy=0;
  for(String name:cases){
   byte[] png=read(new File(root,name+".png"));byte[] zip=archive(png,ArtifactPhoto.sha(png),false);
   boolean old=accept(zip,false);if(old)legacy++;try{ArtifactPhoto.extract(zip);need(old,"default changed");}catch(Exception e){need(!old,"default changed");}
   need(!accept(zip,true),"strict accepted "+name);
   System.out.println("PASS strict held "+name+" default_legacy="+old);
  }
  need(legacy==9,"legacy observed count");System.out.println("ACTUAL ARCHIVE PASS: 2 valid exact bytes; 10 strict holds (9 previously accepted); report/extra held; feature default OFF");
 }
}
