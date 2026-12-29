package pl.localagent.ai;
import java.io.*;
import java.util.*;
import java.util.zip.*;
import java.nio.charset.StandardCharsets;
import org.json.*;
/** Inspect the trusted Blender workflow archive without extracting or executing files. */
final class ArtifactModel {
 static byte[] preview(byte[] archive)throws Exception{
    if(archive==null||archive.length<1||archive.length>ArtifactPhoto.MAX_ZIP)throw new IOException("Za duże archiwum modelu.");
    byte[] preview=null;String validated=null;boolean glb=false,blend=false;Set<String> names=new HashSet<>();long total=0,glbBytes=0;
    try(ZipInputStream zip=new ZipInputStream(new ByteArrayInputStream(archive))){
      ZipEntry e;while((e=zip.getNextEntry())!=null){
        String n=e.getName();if(e.isDirectory()||!n.matches("[A-Za-z0-9_.-]{1,120}")||n.startsWith(".")||!names.add(n)||names.size()>32)throw new IOException("Nieoczekiwany układ archiwum.");
        if(n.equals("preview.png")){preview=ArtifactPhoto.readBounded(zip,ArtifactPhoto.MAX_PNG);total+=preview.length;}
        else if(n.equals("validated.json")){byte[] b=ArtifactPhoto.readBounded(zip,65536);total+=b.length;validated=new String(b,StandardCharsets.UTF_8);}
        else if(n.equals("report.json")){byte[] b=ArtifactPhoto.readBounded(zip,65536);total+=b.length;}
        else if(n.equals("model.glb")||n.equals("model.blend")||n.endsWith(".png")){
          byte[] buf=new byte[8192],first=new byte[4];int k,copied=0;long sum=0;
          while((k=zip.read(buf))!=-1){if(copied<4){int count=Math.min(4-copied,k);System.arraycopy(buf,0,first,copied,count);copied+=count;}sum+=k;total+=k;if(sum>40*1024*1024||total>64*1024*1024)throw new IOException("Za duże dane modelu.");}
          if(n.equals("model.glb")){glb=copied==4&&Arrays.equals(first,new byte[]{'g','l','T','F'});glbBytes=sum;}
          if(n.equals("model.blend"))blend=sum>12;
        }else throw new IOException("Nieznany plik modelu.");
        if(total>64*1024*1024)throw new IOException("Za duże dane modelu.");zip.closeEntry();
      }
    }
    if(!glb||!blend||preview==null||validated==null||!names.contains("report.json"))throw new IOException("Brak zweryfikowanego modelu.");
    Object checked=new JSONObject(validated).opt("glb_verified");boolean valid=Boolean.TRUE.equals(checked);
    if(checked instanceof JSONObject){JSONObject meta=(JSONObject)checked;Object size=meta.opt("file_bytes");valid="glb_metadata".equals(meta.optString("tool"))&&(size instanceof Integer||size instanceof Long)&&((Number)size).longValue()==glbBytes;}
    if(!valid)throw new IOException("Brak zweryfikowanego modelu.");
    return preview;
 }
}
