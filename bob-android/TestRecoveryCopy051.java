package pl.localagent.ai;
import java.io.*;
import java.util.*;
import java.util.zip.*;
import java.nio.charset.StandardCharsets;
public final class TestRecoveryCopy051 {
 static void check(boolean b){if(!b)throw new AssertionError();}
 public static void main(String[] args)throws Exception{
  byte[] original="pre\r\n".getBytes(StandardCharsets.UTF_8);
  Undo050.Record r=new Undo050.Record("id","proj","src/script.py","content://private/doc",Undo050.sha(new byte[]{1}),original,false);
  byte[] data=RecoveryCopy051.archive(r,"proj");Map<String,byte[]> rows=new HashMap<>();
  try(ZipInputStream zip=new ZipInputStream(new ByteArrayInputStream(data))){for(ZipEntry e;(e=zip.getNextEntry())!=null;){ByteArrayOutputStream out=new ByteArrayOutputStream();byte[] part=new byte[128];for(int n;(n=zip.read(part))!=-1;)out.write(part,0,n);rows.put(e.getName(),out.toByteArray());}}
  check(rows.keySet().equals(new HashSet<>(Arrays.asList("oryginal.txt","DO-ODZYSKANIA.txt"))));check(Arrays.equals(rows.get("oryginal.txt"),original));
  String header=new String(rows.get("DO-ODZYSKANIA.txt"),StandardCharsets.UTF_8);check(header.contains("niepotwierdzony")&&header.contains(Undo050.sha(original))&&!header.contains("content://"));
  try{RecoveryCopy051.archive(r,"other");throw new AssertionError("wrong project allowed");}catch(IOException ok){}
  check(RecoveryCopy051.requested("Pobierz kopię ostatniej poprawki"));check(!RecoveryCopy051.requested("napisz poradnik jak pobrać kopię"));
  System.out.println("PASS: verified exact ZIP recovery bytes, uncertain journal state, wrong project rejected, no source URI disclosed.");
 }
}
