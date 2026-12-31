package pl.localagent.ai;
import java.io.*;
import java.util.*;
import java.util.regex.*;
import org.json.*;
final class RemoveBranch069 {
 static final String BAD="Nie odłączyłem zespołu. Wskaż bieżący własny model i dokładną nazwę części wraz z elementami na niej. Nie usuwam całości ani części zależnych od wspólnej podpory poza zespołem. Oryginał zachowany.";
 static final Pattern P=Pattern.compile("(?:usun|odlacz|wyjmij) (?:czesc|element|zespol) ([a-z0-9_-]{1,32}) wraz z (?:elementami|czesciami) (?:na niej|na nim|opartymi na niej|opartymi na nim)(?: z modelu)?");
 static String request(String text){Matcher m=P.matcher(NaturalChat.fold(text).trim().replaceAll("\\s+"," ").replaceAll("[ .!?]+$",""));return m.matches()?m.group(1):null;}
 static void need(boolean b)throws IOException{if(!b)throw new IOException(BAD);}
 static class Converted{JSONObject recipe,proof;}
 static Converted convert(JSONObject source,String name)throws Exception{
  JSONObject r=CreativeProtocol.validate(source);JSONArray parts=r.getJSONArray("parts"),ms=r.getJSONArray("materials");int n=parts.length();
  need(Arrays.asList("model_z_opisu","model_z_ukladu","wlasny_model_wymiarowy","wlasny_szkic").contains(r.getString("name"))&&n>=2&&n<=12);
  int i=LiftSupport069.find(parts,name);need(i>=0);Set<Integer> edges=PartEdit067.graph(r);TreeSet<Integer> desc=new TreeSet<>();desc.add(i);
  while(true){TreeSet<Integer> next=new TreeSet<>(desc);for(int e:edges)if(desc.contains(e/n))next.add(e%n);if(next.equals(desc))break;desc=next;}
  need(desc.size()>1&&desc.size()<n);for(int e:edges)need(!desc.contains(e%n)||desc.contains(e/n)||e%n==i);
  JSONArray kept=new JSONArray(),removed=new JSONArray(),names=new JSONArray(),mats=new JSONArray();Map<Integer,Integer> map=new HashMap<>();Set<String> used=new HashSet<>();
  for(int k=0;k<n;k++){JSONObject p=parts.getJSONObject(k);if(desc.contains(k))removed.put(p.getString("name"));else{map.put(k,kept.length());JSONObject q=new JSONObject(p.toString());if(k!=kept.length()&&!q.has("uv_phase_index"))q.put("uv_phase_index",k);kept.put(q);names.put(p.getString("name"));used.add(p.getString("material"));}}
  for(int k=0;k<ms.length();k++){JSONObject m=ms.getJSONObject(k);if(used.contains(m.getString("id")))mats.put(m);}
  int nn=kept.length();Set<Integer> expected=new HashSet<>();for(int e:edges)if(map.containsKey(e/n)&&map.containsKey(e%n))expected.add(map.get(e/n)*nn+map.get(e%n));
  r.put("parts",kept).put("materials",mats);r=CreativeProtocol.validate(r);need(PartEdit067.graph(r).equals(expected)&&SketchEdit059.same(r.getJSONArray("parts"),kept)&&SketchEdit059.same(r.getJSONArray("materials"),mats));
  Converted out=new Converted();out.recipe=r;out.proof=new JSONObject().put("root",name).put("removed",removed).put("retained",names);return out;
 }
 static AbsoluteModel064.Result build(File cache,String name,JSONObject before)throws Exception{
  need(before!=null&&"local_blender".equals(before.optString("kind")));LocalBlender059.bytes(before);String previous=LocalBlender059.revision(before);need(previous!=null);
  JSONObject old=CreativeProtocol.validate(before.getJSONObject("recipe"));Converted changed=convert(old,name);JSONObject e=changed.proof;AbsoluteModel064.Result orig=AbsoluteModel064.pack(cache,old),out=AbsoluteModel064.pack(cache,changed.recipe);PartMaterial069.Sig a=PartMaterial069.signature(cache,orig.archive,old),b=PartMaterial069.signature(cache,out.archive,changed.recipe);
  JSONArray retained=e.getJSONArray("retained");need(b.parts.size()==retained.length());for(int k=0;k<retained.length();k++){String key=retained.getString(k);need(b.parts.containsKey(key)&&SketchEdit059.same(a.parts.get(key),b.parts.get(key)));}
  JSONObject proof=SceneHostCompiler068.verify(cache,out.archive,false);out.anchor.put("previous_sketch",previous).put("remove_branch069",e.put("source_revision",previous).put("artifact_sha256",proof.getString("artifact_sha256")).put("model_invoked",false));
  List<String> removed=new ArrayList<>();JSONArray ar=e.getJSONArray("removed");for(int k=0;k<ar.length();k++)removed.add(ar.getString(k));
  out.answer="Odłączyłem z modelu zespół "+name+": "+String.join(", ",removed)+". Zachowałem położenia, geometrię, UV, materiały i kontakty pozostałych części. Nowy GLB i edytowalna recepta w ZIP. Oryginał bez zmian; nie usuwam plików. To kontrola geometrii, nie ocena nośności.";return out;
 }
}
