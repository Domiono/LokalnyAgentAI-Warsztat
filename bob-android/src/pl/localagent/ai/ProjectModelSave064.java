package pl.localagent.ai;
import java.io.*;
import java.util.*;
import java.util.regex.*;
import java.util.zip.*;
import java.nio.*;
import java.nio.charset.StandardCharsets;
import org.json.*;
final class ProjectModelSave064{
 static final int LIMIT=8*1024*1024;
 static final String BAD="Nie zapisałem modelu. Najpierw utwórz lub otwórz jego wynik w rozmowie i wybierz nową nazwę GLB w katalogu projektu. Nie nadpisuję plików.";
 static String request(String t){Matcher m=Pattern.compile("(?iu)(?:zapisz|wyeksportuj) (?:ten|ostatni) model (?:3D )?(?:w|do) (?:projektu|projekcie) jako ([A-Za-z0-9_-][A-Za-z0-9_.-]{0,80}\\.glb)[?!]?").matcher(t.trim());return m.matches()?m.group(1):null;}
 static void need(boolean b)throws IOException{if(!b)throw new IOException(BAD);}
 static class Result{byte[] raw;GlbScene060.Metrics metrics;Result(byte[] a,GlbScene060.Metrics m){raw=a;metrics=m;}}
 static Result extract(File cache,byte[] archive)throws Exception{
  need(archive!=null&&archive.length>0&&archive.length<=ArtifactPhoto.MAX_ZIP);byte[] raw=null;Set<String> names=new HashSet<>();long total=0;
  try(ZipInputStream z=new ZipInputStream(new ByteArrayInputStream(archive))){ZipEntry e;byte[] b=new byte[8192];
   while((e=z.getNextEntry())!=null){String n=e.getName();need(!e.isDirectory()&&n.matches("[A-Za-z0-9_-][A-Za-z0-9_.-]{0,119}")&&names.add(n.toLowerCase(Locale.ROOT))&&names.size()<=32);
    boolean model=n.equals("model.glb");ByteArrayOutputStream out=model?new ByteArrayOutputStream():null;int len;
    while((len=z.read(b))!=-1){total+=len;need(total<=64L*1024*1024);if(model){need(out.size()+len<=LIMIT);out.write(b,0,len);}}
    z.closeEntry();if(model)raw=out.toByteArray();
   }
  }
  need(raw!=null&&raw.length>=28);File f=File.createTempFile("verified-save-",".glb",cache);
  try{GlbFit062.write(f,raw);GlbScene060.Metrics m=new GlbScene060.Metrics();try(FileInputStream in=new FileInputStream(f)){GlbScene060.inspect(in.getChannel(),null,null,m);}
   int n=ByteBuffer.wrap(raw,12,4).order(ByteOrder.LITTLE_ENDIAN).getInt();JSONObject doc=new JSONObject(new String(raw,20,n,StandardCharsets.UTF_8));JSONArray images=doc.optJSONArray("images");if(images!=null)for(int i=0;i<images.length();i++){JSONObject r=images.getJSONObject(i);need(!r.has("uri")&&r.has("bufferView"));}
   return new Result(raw,m);
  }finally{f.delete();}
 }
}
