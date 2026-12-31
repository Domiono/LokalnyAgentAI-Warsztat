package pl.localagent.ai;
import java.io.*;import java.nio.file.*;import java.util.*;
import org.json.*;
public final class TestSphereCache068{
 static void check(boolean b,String m){if(!b)throw new AssertionError(m);}
 public static void main(String[] args)throws Exception{
  check(args.length==1&&args[0].startsWith("/data/local/tmp/bob-spherecache068-"),"disposable test root");
  File root=new File(args[0]);root.mkdirs();File map=new File(root,UUID.randomUUID().toString()),previews=new File(root,"previews");
  MaterialEngine.write(map,MaterialProtocol.preset("wood",1024,42));
  String originalImage=ChatMedia.save(previews,Files.readAllBytes(new File(map,"basecolor.png").toPath()));
  JSONObject row=new JSONObject().put("role","assistant").put("anchor",new JSONObject().put("kind","material")).put("material_id",map.getName()).put("image",originalImage);
  JSONArray history=new JSONArray().put(row);PbrSphere059.Cache cache=new PbrSphere059.Cache();
  long start=System.nanoTime();PbrSphere059.Preview first=PbrSphere059.preview(history,root,previews,"lewej",cache);long cold=System.nanoTime()-start;
  check(first.image!=null&&!first.reused,"actual first render");
  byte[] png=Files.readAllBytes(new File(previews,first.image).toPath());
  start=System.nanoTime();PbrSphere059.Preview again=PbrSphere059.preview(history,root,previews,"lewej",cache);long warm=System.nanoTime()-start;
  check(again.reused&&again.image.equals(first.image)&&Arrays.equals(png,Files.readAllBytes(new File(previews,again.image).toPath())),"exact byte cache hit");
  PbrSphere059.Preview other=PbrSphere059.preview(history,root,previews,"prawej",cache);check(!other.reused&&other.image!=null&&!other.image.equals(first.image),"different light fresh render");
  check(PbrSphere059.preview(history,root,previews,"lewej",cache).reused,"two sides bounded");
  Path normal=new File(map,"normal.png").toPath();byte[] raw=Files.readAllBytes(normal);java.nio.file.attribute.FileTime stamp=Files.getLastModifiedTime(normal);byte[] broken=raw.clone();broken[broken.length-1]^=1;Files.write(normal,broken);Files.setLastModifiedTime(normal,stamp);
  PbrSphere059.Preview invalid=PbrSphere059.preview(history,root,previews,"lewej",cache);check(invalid.image==null&&PbrVerify054.INVALID.equals(invalid.answer),"same size/mtime corruption held, no reuse");
  Files.write(normal,raw);Files.setLastModifiedTime(normal,stamp);
  PbrSphere059.Preview fresh=PbrSphere059.preview(history,root,previews,"lewej",cache);check(!fresh.reused&&first.image.equals(fresh.image),"restore requires fresh exact render");
  history.put(new JSONObject().put("context_reset",true));check(PbrSphere059.preview(history,root,previews,"lewej",cache).image==null&&cache.key==null,"context reset invalidates cache");
  System.out.println("Actual native 1024 sphere cold ms="+cold/1000000.0+" exact SHA reuse ms="+warm/1000000.0+" PNG SHA="+ArtifactPhoto.sha(png));
  System.out.println("PASS native exact source/preview reuse, both light sides, same-size timestamp-preserved corruption, restored fresh render and context reset.");
 }
}
