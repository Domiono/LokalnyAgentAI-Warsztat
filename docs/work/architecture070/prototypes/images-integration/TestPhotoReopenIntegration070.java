package pl.localagent.ai;
import java.io.*;
import java.nio.file.*;
import java.util.*;
import org.json.*;
final class TestPhotoReopenIntegration070 {
 static void need(boolean b,String m){if(!b)throw new AssertionError(m);}
 static JSONObject row(String name)throws Exception{return new JSONObject().put("role","assistant").put("image",name).put("result_url","https://github.com/example/synthetic/actions/runs/1");}
 static byte[] read(File f)throws Exception{try(InputStream in=new FileInputStream(f)){return ArtifactPhoto.readBounded(in,ArtifactPhoto.MAX_PNG);}}
 public static void main(String[] args)throws Exception{
  File fixtures=new File(args[0]);Path root=Files.createTempDirectory("photo-reopen-test");
  try{
   String[] names={"valid_rgb","valid_rgba","truncated","constant_rgb","partial_alpha"};
   for(String n:names){
    byte[] raw=read(new File(fixtures,n+".png"));String h=ArtifactPhoto.sha(raw)+".png";Path f=root.resolve(h);Files.write(f,raw);JSONObject r=row(h);JSONArray history=new JSONArray().put(r);
    need(PhotoReopen054.latest(history,root.toFile())!=null,"legacy default changed "+n);
    boolean strict=n.startsWith("valid_");need((PhotoReopen054.latest(history,root.toFile(),true)!=null)==strict,"strict result "+n);
    need(Arrays.equals(Files.readAllBytes(f),raw),"source mutated");
    if(strict){
     need(PhotoReopen054.latest(new JSONArray().put(r).put(new JSONObject().put("context_reset",true)),root.toFile(),true)==null,"context boundary");
     // Same filename, different bytes rejected by content address.
     byte[] tamper=raw.clone();tamper[tamper.length-1]^=1;Files.write(f,tamper);need(PhotoReopen054.latest(history,root.toFile(),true)==null,"same-name byte change");Files.write(f,raw);
     Path other=root.resolve("target-"+n);Files.move(f,other);Files.createSymbolicLink(f,other);need(PhotoReopen054.latest(history,root.toFile(),true)==null,"symlink");Files.delete(f);Files.move(other,f);
    }
    System.out.println("PASS history "+n+" strict="+strict+" source preserved");
   }
  }finally{try(java.util.stream.Stream<Path> files=Files.list(root)){for(Path p:files.toArray(Path[]::new))Files.deleteIfExists(p);}Files.delete(root);}
  System.out.println("ACTUAL REOPEN PASS: 2 valid, 3 malformed/profile held, tamper/symlink/context reset held, default OFF");
 }
}
