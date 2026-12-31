package pl.localagent.ai;
import java.io.*;
import java.util.*;
import java.util.regex.*;
import org.json.*;
final class Footprint069 {
 static final String BAD="Nie zmieniłem obrysu części. Potrzebuję bieżącego własnego modelu z płaskimi podporami na podłodze, jednoznacznego wymiaru i zgody na zachowanie odstępów podpór od krawędzi. Nie zgaduję kontaktów i nie zmieniam oryginału.";
 static final double EPS=PartEdit067.EPS;
 static final String N="([0-9]{1,3}(?:[.,][0-9]{1,2})?)";
 static final Pattern P=Pattern.compile("(?:zmien|ustaw) (szerokosc|glebokosc|wymiary) (?:czesci |elementu )?([a-z0-9_-]{1,32}) (?:na|do) "+N+"(?:\\s*(?:x|×|na)\\s*"+N+")? cm(?:,? i|,)? (?:dopasuj (?:wszystkie )?(?:podpory|nogi|wsporniki),? )?zachowaj (?:odstepy|odleglosci) (?:podpor|nog|wspornikow) od krawedzi");
 static final Map<String,String> ALIASES=NaturalComposition066.map("blatu","blat","polki","polka","platformy","platforma","podstawy","podstawa","podestu","podest","plyty","plyta","deski","deska","belki","belka");
 static class Cmd{String mode,name;double v;Double w;}
 static Cmd request(String text){String t=NaturalChat.fold(text).trim().replaceAll("\\s+"," ").replaceAll("[ .!?]+$","");Matcher m=P.matcher(t);if(!m.matches())return null;Cmd c=new Cmd();c.mode=m.group(1);c.name=m.group(2);c.v=Double.parseDouble(m.group(3).replace(',','.'))/100;c.w=m.group(4)==null?null:Double.parseDouble(m.group(4).replace(',','.'))/100;return c;}
 static void need(boolean b)throws IOException{if(!b)throw new IOException(BAD);}
 static class Revision{JSONObject recipe,proof;}
 static Revision revise(JSONObject source,Cmd c)throws Exception{
  JSONObject r=CreativeProtocol.validate(source),old=new JSONObject(r.toString());JSONArray parts=r.getJSONArray("parts"),before=old.getJSONArray("parts");int n=parts.length();
  need(Arrays.asList("model_z_opisu","model_z_ukladu","wlasny_model_wymiarowy","wlasny_szkic").contains(r.getString("name"))&&n>=2&&n<=12);
  need(c.mode.equals("wymiary")==(c.w!=null));String name=c.name;int i=LiftSupport069.find(parts,name);if(i<0){name=ALIASES.getOrDefault(name,name);i=LiftSupport069.find(parts,name);}need(i>=0&&parts.getJSONObject(i).getString("shape").equals("box"));
  Set<Integer> edges=PartEdit067.graph(r);TreeSet<Integer> parents=new TreeSet<>();for(int e:edges)if(e%n==i)parents.add(e/n);need(!parents.isEmpty());
  for(int e:edges)need((!parents.contains(e/n)||e%n==i)&&!parents.contains(e%n));
  TreeMap<Integer,Double> axes=new TreeMap<>();if(c.w!=null){axes.put(0,c.v);axes.put(1,c.w);}else axes.put(c.mode.equals("szerokosc")?0:1,c.v);
  JSONObject p=parts.getJSONObject(i);double[][] ob=SketchParts060.bounds(p);JSONArray ps=p.getJSONArray("size"),proof=new JSONArray();boolean changed=false;
  for(Map.Entry<Integer,Double> entry:axes.entrySet()){int k=entry.getKey();double v=entry.getValue();need(v>=.015&&v<=4);changed|=Math.abs(ps.getDouble(k)-v)>EPS;}need(changed);
  for(Map.Entry<Integer,Double> entry:axes.entrySet()){int k=entry.getKey();double v=entry.getValue(),delta=v-ps.getDouble(k);ps.put(k,v);
   for(int j:parents){JSONObject s=parts.getJSONObject(j);double[][] b=SketchParts060.bounds(s);double lo=b[k][0]-ob[k][0],hi=ob[k][1]-b[k][1];need(Math.abs(b[2][0])<EPS&&lo>=-EPS&&hi>=-EPS);if(Math.abs(delta)<=EPS)continue;
    JSONArray size=s.getJSONArray("size"),pos=s.getJSONArray("position");String kind;
    if(Math.abs(lo-hi)<=EPS){double d=size.getDouble(k)+delta;need(s.getString("shape").equals("box")&&d>=.015&&d<=4);size.put(k,d);kind="span";}
    else if(lo<hi){pos.put(k,pos.getDouble(k)-delta/2);kind="low";}else{pos.put(k,pos.getDouble(k)+delta/2);kind="high";}
    proof.put(new JSONArray().put(s.getString("name")).put(k).put(kind).put(lo).put(hi));
   }
  }
  r=CreativeProtocol.validate(r);parts=r.getJSONArray("parts");need(PartEdit067.graph(r).equals(edges)&&SketchEdit059.same(r.getJSONArray("materials"),old.getJSONArray("materials")));double[][] nb=SketchParts060.bounds(parts.getJSONObject(i));
  for(int q=0;q<proof.length();q++){JSONArray a=proof.getJSONArray(q);int k=a.getInt(1),j=LiftSupport069.find(parts,a.getString(0));double[][] b=SketchParts060.bounds(parts.getJSONObject(j));double left=b[k][0]-nb[k][0],right=nb[k][1]-b[k][1];String kind=a.getString(2);need(left>=-EPS&&right>=-EPS&&(kind.equals("high")||Math.abs(left-a.getDouble(3))<EPS)&&(kind.equals("low")||Math.abs(right-a.getDouble(4))<EPS));}
  ArrayList<String> names=new ArrayList<>();
  for(int j=0;j<n;j++){JSONObject a=before.getJSONObject(j),b=parts.getJSONObject(j);for(String k:new String[]{"name","shape","material","rotation","bevel"})need(SketchEdit059.same(a.get(k),b.get(k)));JSONArray sa=a.getJSONArray("size"),sb=b.getJSONArray("size"),pa=a.getJSONArray("position"),pb=b.getJSONArray("position");
   for(int k=0;k<3;k++)if(!axes.containsKey(k))need(sa.getDouble(k)==sb.getDouble(k)&&pa.getDouble(k)==pb.getDouble(k));
   if(!parents.contains(j)&&j!=i)need(SketchEdit059.same(a,b));if(j==i){need(SketchEdit059.same(pa,pb));for(int k:axes.keySet())need(Math.abs(sb.getDouble(k)-axes.get(k))<EPS);}if(parents.contains(j))names.add(b.getString("name"));
  }Collections.sort(names);JSONArray nn=new JSONArray();for(String x:names)nn.put(x);
  Revision out=new Revision();out.recipe=r;out.proof=new JSONObject().put("target",name).put("old_size_m",before.getJSONObject(i).getJSONArray("size")).put("new_size_m",parts.getJSONObject(i).getJSONArray("size")).put("supports",nn).put("edges",proof);return out;
 }
 static AbsoluteModel064.Result build(File cache,Cmd c,JSONObject before)throws Exception{
  need(before!=null&&"local_blender".equals(before.optString("kind")));LocalBlender059.bytes(before);String previous=LocalBlender059.revision(before);need(previous!=null);Revision changed=revise(before.getJSONObject("recipe"),c);JSONObject e=changed.proof;
  AbsoluteModel064.Result out=AbsoluteModel064.pack(cache,changed.recipe);JSONObject proof=SceneHostCompiler068.verify(cache,out.archive,false);out.anchor.put("previous_sketch",previous).put("footprint069",e.put("source_revision",previous).put("artifact_sha256",proof.getString("artifact_sha256")).put("model_invoked",false));JSONArray size=e.getJSONArray("new_size_m");
  out.answer=String.format(Locale.ROOT,"Zmieniłem obrys części %s na %.2f × %.2f cm. Dopasowałem %d podpór, zachowując wskazane odstępy od krawędzi. Wszystkie wysokości, materiały i kontakty zachowane. Sprawdziłem rzeczywisty GLB; oryginał bez zmian. To kontrola geometrii, nie ocena nośności.",e.getString("target"),size.getDouble(0)*100,size.getDouble(1)*100,e.getJSONArray("supports").length());return out;
 }
}
