package pl.localagent.ai;
import java.io.*;
import java.util.*;
import java.util.regex.*;
import org.json.*;
final class Symmetry069{
 static final String BAD="Nie dodałem symetrycznej kopii. Potrzebuję bieżącego własnego modelu z płaskimi podporami, dokładnej nazwy części, powierzchni odniesienia i kierunku symetrii. Nie kopiuję części mających wspólną podporę poza wskazaną grupą ani brył nachodzących na oryginał. Oryginał zachowany.";
 static final double EPS=PartEdit067.EPS;
 static final Pattern P=Pattern.compile("(?:skopiuj|powiel) (?:czesc|element) ([a-z0-9_-]{1,32})( wraz z (?:elementami|czesciami) (?:na niej|na nim))? symetrycznie wzgledem srodka ([a-z0-9_-]{1,32}),? wzdluz (szerokosci|glebokosci)");
 static final Map<String,String> ALIASES=NaturalComposition066.map("blatu","blat","polki","polka","platformy","platforma","podstawy","podstawa","podestu","podest","plyty","plyta","deski","deska","belki","belka");
 static class Cmd{String name,reference;int axis;boolean include;}
 static Cmd request(String text){String t=NaturalChat.fold(text).trim().replaceAll("\\s+"," ").replaceAll("[ .!?]+$","");Matcher m=P.matcher(t);if(!m.matches())return null;Cmd c=new Cmd();c.name=m.group(1);c.include=m.group(2)!=null;c.reference=m.group(3);c.axis=m.group(4).equals("szerokosci")?0:1;return c;}
 static void need(boolean b)throws IOException{if(!b)throw new IOException(BAD);}
 static int find(JSONArray parts,String name)throws Exception{int i=LiftSupport069.find(parts,name);return i<0?LiftSupport069.find(parts,ALIASES.getOrDefault(name,name)):i;}
 static class Converted{JSONObject recipe,proof;}
 static Converted convert(JSONObject source,Cmd c)throws Exception {
  JSONObject r=CreativeProtocol.validate(source),old=new JSONObject(r.toString());JSONArray parts=r.getJSONArray("parts");int n=parts.length();
  need(Arrays.asList("model_z_opisu","model_z_ukladu","wlasny_model_wymiarowy","wlasny_szkic").contains(r.getString("name"))&&n>=2&&n<12);
  int i=find(parts,c.name),j=find(parts,c.reference);need(i>=0&&j>=0&&i!=j&&parts.getJSONObject(j).getString("shape").equals("box"));
  Set<Integer> edges=PartEdit067.graph(r),ps=new HashSet<>();for(int e:edges)if(e%n==i)ps.add(e/n);need(ps.size()==1&&ps.contains(j));
  TreeSet<Integer> desc=new TreeSet<>();desc.add(i);while(true){TreeSet<Integer> next=new TreeSet<>(desc);for(int e:edges)if(desc.contains(e/n))next.add(e%n);if(next.equals(desc))break;desc=next;}
  need((c.include||desc.size()==1)&&!desc.contains(j)&&n+desc.size()<=12);for(int e:edges)need(!desc.contains(e%n)||desc.contains(e/n)||(e/n==j&&e%n==i));
  double center=parts.getJSONObject(j).getJSONArray("position").getDouble(c.axis);double[] side=SketchParts060.bounds(parts.getJSONObject(i))[c.axis];need(side[1]<center-EPS||side[0]>center+EPS);boolean low=side[1]<center-EPS;
  for(int k:desc){double[] v=SketchParts060.bounds(parts.getJSONObject(k))[c.axis];need(low?v[1]<center-EPS:v[0]>center+EPS);}
  Set<String> names=new HashSet<>();for(int k=0;k<n;k++)names.add(parts.getJSONObject(k).getString("name").toLowerCase(Locale.ROOT));Map<Integer,Integer> mapping=new HashMap<>();JSONArray pairs=new JSONArray();
  for(int k:desc){JSONObject p=parts.getJSONObject(k),q=new JSONObject(p.toString());String name=p.getString("name"),label=name+"_lustro";need(label.length()<=32&&!names.contains(label));q.put("name",label);JSONArray pos=q.getJSONArray("position");pos.put(c.axis,2*center-pos.getDouble(c.axis));mapping.put(k,parts.length());parts.put(q);pairs.put(new JSONArray().put(name).put(label));}
  int nn=parts.length();Set<Integer> expected=new HashSet<>();for(int e:edges){expected.add(e/n*nn+e%n);if(desc.contains(e/n)&&desc.contains(e%n))expected.add(mapping.get(e/n)*nn+mapping.get(e%n));}expected.add(j*nn+mapping.get(i));
  r=CreativeProtocol.validate(r);JSONArray fresh=r.getJSONArray("parts");need(PartEdit067.graph(r).equals(expected)&&SketchEdit059.same(r.getJSONArray("materials"),old.getJSONArray("materials")));for(int k=0;k<n;k++)need(SketchEdit059.same(fresh.getJSONObject(k),old.getJSONArray("parts").getJSONObject(k)));
  for(int k:desc){double[][] a=SketchParts060.bounds(parts.getJSONObject(k)),b=SketchParts060.bounds(fresh.getJSONObject(mapping.get(k)));for(int h=0;h<3;h++)for(int v=0;v<2;v++)need(Math.abs(b[h][v]-(h==c.axis?2*center-a[h][1-v]:a[h][v]))<EPS);}
  Converted out=new Converted();out.recipe=r;out.proof=new JSONObject().put("reference",parts.getJSONObject(j).getString("name")).put("axis",c.axis).put("center_m",center).put("pairs",pairs);return out;
 }
 static AbsoluteModel064.Result build(File cache,Cmd c,JSONObject before)throws Exception{
  need(before!=null&&"local_blender".equals(before.optString("kind")));LocalBlender059.bytes(before);String previous=LocalBlender059.revision(before);need(previous!=null);
  JSONObject old=CreativeProtocol.validate(before.getJSONObject("recipe"));Converted changed=convert(old,c);JSONObject e=changed.proof;AbsoluteModel064.Result orig=AbsoluteModel064.pack(cache,old),out=AbsoluteModel064.pack(cache,changed.recipe);PartMaterial069.Sig a=PartMaterial069.signature(cache,orig.archive,old),b=PartMaterial069.signature(cache,out.archive,changed.recipe);
  for(String name:a.parts.keySet())need(SketchEdit059.same(a.parts.get(name),b.parts.get(name)));JSONArray pairs=e.getJSONArray("pairs");for(int k=0;k<pairs.length();k++){JSONArray p=pairs.getJSONArray(k);JSONObject x=a.parts.get(p.getString(0)),y=b.parts.get(p.getString(1));for(String key:new String[]{"pbr","image","surface"})need(SketchEdit059.same(x.get(key),y.get(key)));}
  JSONObject proof=SceneHostCompiler068.verify(cache,out.archive,false);out.anchor.put("previous_sketch",previous).put("symmetry069",e.put("source_revision",previous).put("artifact_sha256",proof.getString("artifact_sha256")).put("model_invoked",false));
  out.answer="Dodałem symetryczną kopię "+pairs.length()+" części względem środka "+e.getString("reference")+". Położenia i obrysy kopii są odbite, materiały te same; orientacji wzoru tekstur nie odwracałem. Wszystkie wcześniejsze części, UV i materiały zachowane. Sprawdziłem rzeczywisty GLB, kontakty i brak przenikania. ZIP zawiera nowy model i receptę. Oryginał bez zmian.";return out;
 }
}
