package pl.localagent.ai;
import java.io.*;
import java.util.*;
import java.util.regex.*;
import org.json.*;
final class AppendPart069{
 static final String BAD="Nie dodałem części do modelu. Potrzebuję bieżącego własnego modelu, nazwy płaskiej powierzchni oraz kompletnego opisu nowych brył, ich wymiarów i położenia. Sprawdzam pełne podparcie i brak przenikania; oryginał zachowany.";
 static final double EPS=PartEdit067.EPS;
 static final Pattern HEAD=Pattern.compile("na (srodku )?("+NaturalComposition066.ID+") (?:dodaj|postaw|poloz|umiesc|ustaw) (.+)"),OFFSET=Pattern.compile(",?\\s*("+NaturalComposition066.N+") cm (w prawo|w lewo|do przodu|do tylu) od srodka");
 static final Map<String,String> EXTRA=NaturalComposition066.map("deski","deska","desce","deska","plycie","plyta");
 static class Cmd{String parent,name,shape,hex,surface;double[] dims;int count,axis;double dist;boolean bad;}
 static double cm(String s){return Double.parseDouble(s.replace(',','.'))/100;}
 static Cmd request(String text){
  String t=NaturalChat.fold(text).trim().replaceAll("\\s+"," ").replaceAll("[ .!?]+$","");Matcher m=HEAD.matcher(t);if(!m.matches())return null;Matcher d=NaturalComposition066.DESC.matcher(m.group(3));if(!d.matches())return null;
  Cmd c=new Cmd();c.bad=true;String count=d.group(1)==null?"1":NaturalComposition066.COUNTS.get(d.group(1)),shape=NaturalComposition066.SHAPES.get(d.group(4));c.name=d.group(5);String tail=d.group(6);
  if(count==null||c.name==null||!Arrays.asList("bryla","walec").contains(shape))return c;
  c.count=Integer.parseInt(count);c.parent=m.group(2);c.shape=shape.equals("bryla")?"box":"cylinder";c.hex=RelationalModel065.color(NaturalComposition066.COLORS.get(d.group(2)));c.surface=NaturalComposition066.MATERIAL.getOrDefault(d.group(3),"solid");
  String rest=null;
  for(int k=0;k<4;k++){Matcher q=NaturalComposition066.DIMS[k].matcher(tail);if(!q.lookingAt()||k==3&&!shape.equals("walec"))continue;
   c.dims=k==3?new double[]{cm(q.group(1)),cm(q.group(1)),cm(q.group(2))}:new double[]{cm(q.group(1)),cm(q.group(2)),cm(q.group(3))};rest=tail.substring(q.end()).trim();break;}
  if(rest==null||shape.equals("walec")&&Math.abs(c.dims[0]-c.dims[1])>EPS)return c;
  Matcher q=OFFSET.matcher(rest);
  if(c.count==1&&rest.isEmpty()&&m.group(1)!=null){}
  else if(c.count==1&&m.group(1)==null&&q.matches()){
   String dir=q.group(2);c.axis=dir.equals("w prawo")||dir.equals("w lewo")?0:1;c.dist=cm(q.group(1))*(dir.equals("w lewo")||dir.equals("do przodu")?-1:1);
  }else if(c.count>=2&&m.group(1)==null&&(q=NaturalComposition066.ROW.matcher(rest)).matches()){
   c.axis=q.group(1).equals("szerokosci")?0:1;c.dist=cm(q.group(2));
  }else return c;c.bad=false;return c;
 }
 static void need(boolean b)throws IOException{if(!b)throw new IOException(BAD);}
 static class Converted{JSONObject recipe,proof;}
 static Converted convert(JSONObject source,Cmd c)throws Exception {
  need(c!=null&&!c.bad);JSONObject r=CreativeProtocol.validate(source),old=new JSONObject(r.toString());JSONArray parts=r.getJSONArray("parts"),ms=r.getJSONArray("materials");int n=parts.length(),nn=n+c.count;
  need(Arrays.asList("model_z_opisu","model_z_ukladu","wlasny_model_wymiarowy","wlasny_szkic").contains(r.getString("name"))&&n>=1&&nn<=12);
  Set<Integer> edges=PartEdit067.graph(r),expected=new HashSet<>();for(int e:edges)expected.add(e/n*nn+e%n);
  int j=LiftSupport069.find(parts,c.parent);if(j<0)j=LiftSupport069.find(parts,EXTRA.getOrDefault(c.parent,NaturalComposition066.ALIASES.getOrDefault(c.parent,c.parent)));need(j>=0);JSONObject p=parts.getJSONObject(j);need(p.getString("shape").equals("box"));double[][] b=SketchParts060.bounds(p);
  for(double v:c.dims)need(v>=.015&&v<=4);need(c.count==1||c.dist>c.dims[c.axis]+EPS);
  JSONObject nw=new JSONObject().put("id","").put("color",new JSONArray().put(PartMaterial069.linear(c.hex.substring(0,2))).put(PartMaterial069.linear(c.hex.substring(2,4))).put(PartMaterial069.linear(c.hex.substring(4,6)))).put("roughness",c.surface.equals("metal")?.4:c.surface.equals("solid")?.65:.72).put("metallic",c.surface.equals("metal")?.65:0.).put("texture",c.surface);
  String material=null;Set<String> ids=new HashSet<>(),names=new HashSet<>();
  for(int k=0;k<ms.length();k++){JSONObject x=ms.getJSONObject(k);ids.add(x.getString("id").toLowerCase(Locale.ROOT));if(material==null&&SketchEdit059.same(PartMaterial069.values(x),PartMaterial069.values(nw)))material=x.getString("id");}
  if(material==null){int k=1;while(ids.contains("local_add_"+k))k++;material="local_add_"+k;ms.put(nw.put("id",material));}
  for(int k=0;k<n;k++)names.add(parts.getJSONObject(k).getString("name").toLowerCase(Locale.ROOT));
  for(String x:names)need(!x.matches(Pattern.quote(c.name)+"_[1-9][0-9]?"));
  JSONArray added=new JSONArray(),offsets=new JSONArray();
  for(int k=0;k<c.count;k++){
   double offset=c.count==1?c.dist:(k-(c.count-1)/2.)*c.dist;String label=c.count==1?c.name:c.name+"_"+(k+1);need(!names.contains(label)&&!names.contains(c.name));
   double[] pos={p.getJSONArray("position").getDouble(0),p.getJSONArray("position").getDouble(1),b[2][1]+c.dims[2]/2};pos[c.axis]+=offset;
   JSONObject q=new JSONObject().put("name",label).put("shape",c.shape).put("position",GlbFit062.array(pos)).put("size",GlbFit062.array(c.dims)).put("rotation",new JSONArray().put(0.).put(0.).put(0.)).put("material",material).put("bevel",0.);
   double[][] qb=SketchParts060.bounds(q);for(int a=0;a<2;a++)need(qb[a][0]>=b[a][0]-EPS&&qb[a][1]<=b[a][1]+EPS);parts.put(q);added.put(label);offsets.put(offset);expected.add(j*nn+n+k);
  }
  r=CreativeProtocol.validate(r);need(PartEdit067.graph(r).equals(expected));for(int k=0;k<n;k++)need(SketchEdit059.same(r.getJSONArray("parts").getJSONObject(k),old.getJSONArray("parts").getJSONObject(k)));for(int k=0;k<old.getJSONArray("materials").length();k++)need(SketchEdit059.same(r.getJSONArray("materials").getJSONObject(k),old.getJSONArray("materials").getJSONObject(k)));
  Converted out=new Converted();out.recipe=r;out.proof=new JSONObject().put("support",p.getString("name")).put("added",added).put("mode",c.count>1?"row_centered":"single").put("axis",c.axis).put("offsets_m",offsets);return out;
 }
 static AbsoluteModel064.Result build(File cache,Cmd c,JSONObject before)throws Exception{
  need(before!=null&&"local_blender".equals(before.optString("kind"))&&!c.bad);LocalBlender059.bytes(before);String previous=LocalBlender059.revision(before);need(previous!=null);
  JSONObject old=CreativeProtocol.validate(before.getJSONObject("recipe"));Converted changed=convert(old,c);JSONObject e=changed.proof;AbsoluteModel064.Result orig=AbsoluteModel064.pack(cache,old),out=AbsoluteModel064.pack(cache,changed.recipe);PartMaterial069.Sig a=PartMaterial069.signature(cache,orig.archive,old),b=PartMaterial069.signature(cache,out.archive,changed.recipe);
  for(String name:a.parts.keySet())need(SketchEdit059.same(a.parts.get(name),b.parts.get(name)));JSONObject proof=SceneHostCompiler068.verify(cache,out.archive,false);
  out.anchor.put("previous_sketch",previous).put("append_part069",e.put("source_revision",previous).put("artifact_sha256",proof.getString("artifact_sha256")).put("model_invoked",false));
  List<String> names=new ArrayList<>();JSONArray ar=e.getJSONArray("added");for(int k=0;k<ar.length();k++)names.add(ar.getString(k));out.answer="Dodałem "+names.size()+" nowych części na "+e.getString("support")+": "+String.join(", ",names)+". Zachowałem dokładne pozycje, kształty, UV i materiały wszystkich wcześniejszych części. Sprawdziłem pełne podparcie i brak przenikania. Rzeczywisty GLB i edytowalna recepta w ZIP; oryginał bez zmian. To kontrola geometrii, nie ocena nośności.";return out;
 }
}
