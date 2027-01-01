package pl.localagent.ai;
import java.nio.file.*;
import java.util.*;
import java.io.*;
import java.util.concurrent.TimeUnit;
import org.json.*;
public final class TestGeometryAssemblyTyped071{
 static double[] vec(JSONArray a)throws Exception{double[] v=new double[a.length()];for(int i=0;i<v.length;i++)v[i]=a.getDouble(i);return v;}
 static GeometryAssemblyTyped071 form(JSONObject a)throws Exception{
  List<GeometryAssemblyTyped071.Component> parts=new ArrayList<>();List<GeometryAssemblyTyped071.Contact> contacts=new ArrayList<>();
  JSONArray rows=a.getJSONArray("assembly");
  for(int i=0;i<rows.length();i++){JSONObject p=rows.getJSONObject(i),f=p.getJSONObject("form");JSONArray rr=f.getJSONArray("parts"),rays=f.getJSONArray("checks");List<GeometryTypedPlan070.Part> shapes=new ArrayList<>();List<GeometryTypedPlan070.Check> checks=new ArrayList<>();
   for(int k=0;k<rr.length();k++){JSONObject q=rr.getJSONObject(k);shapes.add(new GeometryTypedPlan070.Part(GeometryTypedPlan070.Form.valueOf(q.getString("form").toUpperCase(Locale.ROOT)),GeometryTypedPlan070.Op.valueOf(q.getString("op").toUpperCase(Locale.ROOT)),vec(q.getJSONArray("dimensions_cm")),vec(q.getJSONArray("center_cm"))));}
   for(int k=0;k<rays.length();k++){JSONObject q=rays.getJSONObject(k);double[] v=vec(q.getJSONArray("origin_cm"));checks.add(new GeometryTypedPlan070.Check(v[0],v[1],v[2],q.getBoolean("clear"),q.getDouble("distance_cm")));}
   double[] color=vec(f.getJSONArray("material"));for(int k=0;k<color.length;k++)color[k]/=100;
   parts.add(new GeometryAssemblyTyped071.Component(p.getString("name"),new GeometryTypedPlan070(shapes,color,vec(f.getJSONArray("min_cm")),vec(f.getJSONArray("max_cm")),f.getInt("holes"),checks),vec(p.getJSONArray("origin_cm")),vec(p.getJSONArray("pivot_cm"))));
  }
  rows=a.getJSONArray("contacts");
  for(int i=0;i<rows.length();i++){JSONObject q=rows.getJSONObject(i);JSONArray r=q.getJSONArray("samples_cm");double[][] points=new double[r.length()][];for(int k=0;k<r.length();k++)points[k]=vec(r.getJSONArray(k));contacts.add(new GeometryAssemblyTyped071.Contact(q.getString("lower"),q.getString("upper"),points));}
  return new GeometryAssemblyTyped071(parts,contacts);
 }
 static Map<String,byte[]> run(GeometryAssemblyTyped071 p,String node,String script,Map<String,byte[]> reuse,Map<String,byte[]> oldSources)throws Exception{
  Map<String,byte[]> r=new LinkedHashMap<>();
  for(Map.Entry<String,byte[]> e:p.sources().entrySet()){
   if(reuse!=null&&Arrays.equals(e.getValue(),oldSources.get(e.getKey()))){r.put(e.getKey(),reuse.get(e.getKey()));continue;}
   ProcessBuilder pb=new ProcessBuilder(node,"--max-old-space-size=96",script,"--binary");pb.redirectError(ProcessBuilder.Redirect.INHERIT);pb.environment().keySet().removeIf(k->k.toUpperCase(Locale.ROOT).startsWith("NODE_")||k.toUpperCase(Locale.ROOT).startsWith("NPM_"));
   Process child=pb.start();try{try(OutputStream out=child.getOutputStream()){out.write(e.getValue());}
    byte[] b=child.getInputStream().readNBytes(480129);if(!child.waitFor(12,TimeUnit.SECONDS)||child.exitValue()!=0||b.length>480128)throw new AssertionError("worker failed");r.put(e.getKey(),b);
   }finally{if(child.isAlive())child.destroyForcibly();}
  }return r;
 }
 static void held(GeometryAssemblyTyped071 p,String h,Map<String,byte[]> r)throws Exception{try{p.finish(h,r);throw new AssertionError("accepted stale/foreign");}catch(IllegalArgumentException|IOException e){System.out.println("HOLD "+e.getMessage());}}
 public static void main(String[] args)throws Exception{
  Path d=Path.of(args[0]);String node=args[1],script=args[2];
  for(String name:new String[]{"double_holder","recess_disk"}){
   JSONObject a=new JSONObject(Files.readString(d.resolve(name+"-form.json")));GeometryAssemblyTyped071 p=form(a);Map<String,byte[]> s=p.sources(),r=run(p,node,script,null,null);
   String h=GeometryAssemblyHost071.hash(p.plan());byte[] glb=p.finish(h,r);Files.write(d.resolve("java_"+name+".glb"),glb);
   held(p,"f".repeat(64),r);Map<String,byte[]> foreign=new HashMap<>(r);foreign.put("foreign",new byte[128]);held(p,h,foreign);
   JSONArray parts=a.getJSONArray("assembly");JSONObject target=parts.getJSONObject(parts.length()-1);String id=target.getString("name");
   target.getJSONObject("form").put("material",new JSONArray().put(90).put(40).put(20).put(0).put(50));target.put("pivot_cm",new JSONArray().put(1).put(1).put(0));
   GeometryAssemblyTyped071 revised=form(a);Map<String,byte[]> rr=run(revised,node,script,r,s);String hh=GeometryAssemblyHost071.hash(revised.plan());
   held(revised,h,rr);held(revised,hh,r);byte[] changed=revised.finish(hh,rr);Files.write(d.resolve("java_"+name+"_revision.glb"),changed);
   for(String n:r.keySet())if(!n.equals(id)&&!Arrays.equals(r.get(n),rr.get(n)))throw new AssertionError("changed unrelated receipt");
   System.out.println("JAVA TYPED PASS "+name+" "+GeometryAssemblyHost071.hash(glb)+" "+GeometryAssemblyHost071.hash(changed)+" unchanged sibling receipts");
  }
 }
}
