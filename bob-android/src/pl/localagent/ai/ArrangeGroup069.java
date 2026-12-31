package pl.localagent.ai;
import java.io.*;
import java.util.*;
import java.util.regex.*;
import org.json.*;
final class ArrangeGroup069 {
 static final String BAD="Nie zmieniłem układu grupy. Potrzebuję bieżącego własnego modelu, dokładnej nazwy ponumerowanej grupy, jednej wspólnej płaskiej powierzchni i podanego promienia lub rozstawu. Nie przemieszczam wspólnych podpór, nie dopuszczam przenikania ani zmiany oryginału.";
 static final double EPS=PartEdit067.EPS;
 static final String HEAD="rozmiesc (?:czesci |elementy )?grupy ([a-z0-9_-]{1,32}) na ([a-z0-9_-]{1,32})",N=NaturalComposition066.N;
 static final Pattern RING=Pattern.compile(HEAD+" w okregu o promieniu ("+N+") cm"),ROW=Pattern.compile(HEAD+" w rzedzie wzdluz (szerokosci|glebokosci) co ("+N+") cm");
 static class Cmd{String name,reference,mode;int axis;double step;}
 static Cmd request(String text){String t=NaturalChat.fold(text).trim().replaceAll("\\s+"," ").replaceAll("[ .!?]+$","");Matcher m=RING.matcher(t);Cmd c=new Cmd();if(m.matches()){c.mode="ring";c.step=AppendPart069.cm(m.group(3));}else{m=ROW.matcher(t);if(!m.matches())return null;c.mode="row";c.axis=m.group(3).equals("szerokosci")?0:1;c.step=AppendPart069.cm(m.group(4));}c.name=m.group(1);c.reference=m.group(2);return c;}
 static void need(boolean b)throws IOException{if(!b)throw new IOException(BAD);}
 static class Converted{JSONObject recipe,proof;}
 static Converted convert(JSONObject source,Cmd c)throws Exception {
  JSONObject r=CreativeProtocol.validate(source),old=new JSONObject(r.toString());JSONArray parts=r.getJSONArray("parts");int n=parts.length();
  need(Arrays.asList("model_z_opisu","model_z_ukladu","wlasny_model_wymiarowy","wlasny_szkic").contains(r.getString("name"))&&n>=3&&n<=12&&c.step>=.015&&c.step<=4);
  int j=LiftSupport069.find(parts,c.reference);if(j<0)j=LiftSupport069.find(parts,NaturalComposition066.ALIASES.getOrDefault(c.reference,c.reference));need(j>=0&&parts.getJSONObject(j).getString("shape").equals("box")&&LiftSupport069.find(parts,c.name)<0);
  TreeMap<Integer,Integer> ids=new TreeMap<>();Pattern group=Pattern.compile(Pattern.quote(c.name)+"_([1-9][0-9]?)");for(int k=0;k<n;k++){Matcher m=group.matcher(parts.getJSONObject(k).getString("name"));if(m.matches())ids.put(Integer.parseInt(m.group(1)),k);}
  int count=ids.size();need(count>=(c.mode.equals("ring")?3:2)&&count<=8);for(int k=1;k<=count;k++)need(ids.containsKey(k));Set<Integer> roots=new HashSet<>(ids.values());need(!roots.contains(j));
  Set<Integer> edges=PartEdit067.graph(r);Map<Integer,Integer> owners=new HashMap<>();Map<Integer,double[]> offsets=new HashMap<>();JSONArray positions=new JSONArray();boolean changed=false;
  JSONArray center=parts.getJSONObject(j).getJSONArray("position");
  for(int k:ids.keySet()){int i=ids.get(k);Set<Integer> ps=new HashSet<>();for(int e:edges)if(e%n==i)ps.add(e/n);need(ps.size()==1&&ps.contains(j));
   Set<Integer> desc=new HashSet<>();desc.add(i);while(true){Set<Integer> next=new HashSet<>(desc);for(int e:edges)if(desc.contains(e/n))next.add(e%n);if(next.equals(desc))break;desc=next;}
   need(Collections.disjoint(desc,owners.keySet())&&!desc.contains(j));for(int q:desc)need(q==i||!roots.contains(q));for(int e:edges)need(!desc.contains(e%n)||desc.contains(e/n)||(e/n==j&&e%n==i));
   double[] target={center.getDouble(0),center.getDouble(1)};if(c.mode.equals("ring")){double angle=2*Math.PI*(k-1)/count;target[0]+=c.step*Math.cos(angle);target[1]+=c.step*Math.sin(angle);}else target[c.axis]+=(k-1-(count-1)/2.)*c.step;
   JSONArray pos=parts.getJSONObject(i).getJSONArray("position");double[] delta={target[0]-pos.getDouble(0),target[1]-pos.getDouble(1)};changed|=Math.abs(delta[0])>EPS||Math.abs(delta[1])>EPS;
   for(int q:desc){owners.put(q,i);offsets.put(q,delta);}positions.put(new JSONArray().put(parts.getJSONObject(i).getString("name")).put(target[0]).put(target[1]));
  }need(changed);
  for(int i:offsets.keySet()){JSONArray p=parts.getJSONObject(i).getJSONArray("position");for(int k=0;k<2;k++)p.put(k,p.getDouble(k)+offsets.get(i)[k]);}
  r=CreativeProtocol.validate(r);JSONArray fresh=r.getJSONArray("parts");need(PartEdit067.graph(r).equals(edges)&&SketchEdit059.same(r.getJSONArray("materials"),old.getJSONArray("materials")));JSONArray before=old.getJSONArray("parts");TreeSet<String> moved=new TreeSet<>();
  for(int i=0;i<n;i++){JSONObject a=before.getJSONObject(i),b=fresh.getJSONObject(i);if(!owners.containsKey(i)){need(SketchEdit059.same(a,b));continue;}for(String key:new String[]{"name","shape","size","rotation","material","bevel"})need(SketchEdit059.same(a.get(key),b.get(key)));JSONArray x=a.getJSONArray("position"),y=b.getJSONArray("position");need(x.getDouble(2)==y.getDouble(2));for(int k=0;k<2;k++)need(Math.abs(y.getDouble(k)-x.getDouble(k)-offsets.get(i)[k])<EPS);moved.add(b.getString("name"));}
  for(int k=0;k<positions.length();k++){JSONArray p=positions.getJSONArray(k);int i=LiftSupport069.find(fresh,p.getString(0));JSONArray x=fresh.getJSONObject(i).getJSONArray("position");need(Math.abs(x.getDouble(0)-p.getDouble(1))<EPS&&Math.abs(x.getDouble(1)-p.getDouble(2))<EPS);}
  JSONArray names=new JSONArray();for(String p:moved)names.put(p);Converted out=new Converted();out.recipe=r;out.proof=new JSONObject().put("reference",parts.getJSONObject(j).getString("name")).put("mode",c.mode).put("axis",c.axis).put("spacing_m",c.step).put("positions_m",positions).put("moved",names);return out;
 }
 static AbsoluteModel064.Result build(File cache,Cmd c,JSONObject before)throws Exception{
  need(before!=null&&"local_blender".equals(before.optString("kind")));LocalBlender059.bytes(before);String previous=LocalBlender059.revision(before);need(previous!=null);
  JSONObject old=CreativeProtocol.validate(before.getJSONObject("recipe"));Converted changed=convert(old,c);JSONObject e=changed.proof;AbsoluteModel064.Result orig=AbsoluteModel064.pack(cache,old),out=AbsoluteModel064.pack(cache,changed.recipe);PartMaterial069.Sig a=PartMaterial069.signature(cache,orig.archive,old),b=PartMaterial069.signature(cache,out.archive,changed.recipe);need(a.parts.keySet().equals(b.parts.keySet()));
  Set<String> moved=new HashSet<>();JSONArray names=e.getJSONArray("moved");for(int k=0;k<names.length();k++)moved.add(names.getString(k));for(String name:a.parts.keySet()){JSONObject x=a.parts.get(name),y=b.parts.get(name);if(!moved.contains(name))need(SketchEdit059.same(x,y));else{for(String key:new String[]{"pbr","image","surface"})need(SketchEdit059.same(x.get(key),y.get(key)));for(String key:new String[]{"NORMAL","TEXCOORD_0"})need(x.getJSONObject("attrs").getString(key).equals(y.getJSONObject("attrs").getString(key)));}}
  JSONObject proof=SceneHostCompiler068.verify(cache,out.archive,false);out.anchor.put("previous_sketch",previous).put("arrange_group069",e.put("source_revision",previous).put("artifact_sha256",proof.getString("artifact_sha256")).put("model_invoked",false));
  String layout=c.mode.equals("ring")?"w okręgu, zaczynając od prawej strony":"w równym rzędzie wycentrowanym na powierzchni";out.answer="Rozmieściłem "+e.getJSONArray("positions_m").length()+" części "+layout+" na "+e.getString("reference")+". Przesunąłem również ich osobno podparte elementy. Wymiary, wysokości, normalne, UV, materiały i wcześniejsze kontakty zachowane. Sprawdziłem rzeczywisty GLB i brak przenikania. ZIP zawiera nowy model i receptę. Oryginał bez zmian.";return out;
 }
}
