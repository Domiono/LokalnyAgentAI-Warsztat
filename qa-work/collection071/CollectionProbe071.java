package pl.bob.collection;
import java.nio.file.*;import java.nio.charset.StandardCharsets;import java.util.*;import org.json.*;
public final class CollectionProbe071 {
 public static void main(String[] args)throws Exception{
  try {
   JSONObject g=new JSONObject(new String(Files.readAllBytes(Paths.get(args[0])),StandardCharsets.UTF_8));CollectionRules.Spec s=CollectionRules.compile(g);
   JSONObject fixture=new JSONObject(new String(Files.readAllBytes(Paths.get(args[1])),StandardCharsets.UTF_8));JSONArray a=fixture.getJSONArray("rows");
   List<List<String>> rows=new ArrayList<>();for(int i=0;i<a.length();i++){JSONArray r=a.getJSONArray(i);List<String> v=new ArrayList<>();for(int j=0;j<r.length();j++)v.add(r.getString(j));rows.add(v);}
   JSONObject pp=fixture.getJSONObject("parameters");Map<String,String> p=new HashMap<>();Iterator<String> it=pp.keys();while(it.hasNext()){String k=it.next();p.put(k,pp.getString(k));}
   // Actual serialized storage format, reload and verify no mutation before/after query.
   String schema="synthetic-schema";byte[] persisted=CollectionRules.encodeRows(s,rows,schema);List<List<String>> loaded=CollectionRules.decodeRows(s,new String(persisted,StandardCharsets.UTF_8),schema);
   boolean refused=false;try{CollectionRules.decodeRows(s,new String(persisted,StandardCharsets.UTF_8),"wrong");}catch(Exception e){refused=true;}if(!refused)throw new AssertionError("wrong schema accepted");
   List<CollectionRules.Result> out=CollectionRules.run(s,loaded,p);if(!Arrays.equals(persisted,CollectionRules.encodeRows(s,loaded,schema)))throw new AssertionError("source changed");
   JSONArray result=new JSONArray();for(CollectionRules.Result r:out)result.put(new JSONObject().put("label",r.label).put("preview",r.preview).put("format",r.format).put("export",r.export==null?JSONObject.NULL:Base64.getEncoder().encodeToString(r.export)));
   System.out.write((result.toString()+"\n").getBytes(StandardCharsets.UTF_8));
  }catch(Exception e){System.err.println("HOLD "+e.getClass().getSimpleName());System.exit(2);}
 }
}
