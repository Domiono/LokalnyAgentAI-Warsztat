package pl.localagent.ai;
import java.io.*;
import java.util.*;
import java.util.regex.*;
import org.json.*;
final class LiftSupport069{
 static final String BAD="Nie zmieniłem wysokości położenia części. Potrzebuję bieżącego własnego modelu z płaskimi podparciami, nazwy części, nowej wysokości górnej powierzchni albo przesunięcia i zgody na dopasowanie podpór. Nie tracę żadnego kontaktu, nie zmieniam grubości części ani nie zgaduję wcześniejszego modelu.";
 static final double EPS=PartEdit067.EPS;
 static final Pattern P=Pattern.compile("(podnies|obniz|ustaw|zmien) (?:(?:gorna powierzchnie|gore|wysokosc gornej powierzchni) )?(?:(?:czesci|czesc|elementu|element) )?([a-z0-9_-]{1,32}) (na wysokosc|na|do|o) ([0-9]{1,3}(?:[.,][0-9]{1,2})?) cm(?:,? i|,)? (dopasuj|wydluz|skroc) (?:wszystkie )?(podpory|nogi|wsporniki)( do podlogi| do ziemi)?(?:,? zachowaj grubosc|,? bez zmiany grubosci)?");
 static final Map<String,String> ALIASES=NaturalComposition066.map("blatu","blat","blacie","blat","polke","polka","polki","polka","platforme","platforma","platformy","platforma","podstawe","podstawa","podstawy","podstawa","podestu","podest","plyte","plyta","plyty","plyta","deske","deska","belke","belka");
 static class Cmd{String action,name,mode,supportAction,supportName;double value;boolean floor;}
 static Cmd request(String text){String t=NaturalChat.fold(text).trim().replaceAll("\\s+"," ").replaceAll("[ .!?]+$","");Matcher m=P.matcher(t);if(!m.matches())return null;Cmd c=new Cmd();c.action=m.group(1);c.name=m.group(2);c.mode=m.group(3);c.value=Double.parseDouble(m.group(4).replace(',','.'))/100;c.supportAction=m.group(5);c.supportName=m.group(6);c.floor=m.group(7)!=null;return c;}
 static void need(boolean b)throws IOException{if(!b)throw new IOException(BAD);}
 static int find(JSONArray parts,String name)throws Exception{for(int j=0;j<parts.length();j++)if(parts.getJSONObject(j).getString("name").equals(name))return j;return -1;}
 static class Revision{JSONObject recipe,proof;}
 static Revision revise(JSONObject source,Cmd c)throws Exception{
  JSONObject r=CreativeProtocol.validate(source),old=new JSONObject(r.toString());JSONArray parts=r.getJSONArray("parts"),before=old.getJSONArray("parts");int n=parts.length();
  need(Arrays.asList("model_z_opisu","model_z_ukladu","wlasny_model_wymiarowy","wlasny_szkic").contains(r.getString("name"))&&n>=2&&n<=12);
  need(!c.mode.equals("o")||c.action.equals("podnies")||c.action.equals("obniz"));String name=c.name;int i=find(parts,name);if(i<0){name=ALIASES.getOrDefault(name,name);i=find(parts,name);}need(i>=0);
  Set<Integer> edges=PartEdit067.graph(r),parents=new HashSet<>();for(int e:edges)if(e%n==i)parents.add(e/n);need(!parents.isEmpty());
  double oldtop=SketchParts060.bounds(parts.getJSONObject(i))[2][1],newtop=c.mode.equals("o")?oldtop+c.value*(c.action.equals("podnies")?1:-1):c.value,delta=newtop-oldtop;need(Math.abs(delta)>EPS&&newtop>0&&newtop<=4);
  need((!c.action.equals("podnies")&&!c.supportAction.equals("wydluz")||delta>0)&&(!c.action.equals("obniz")&&!c.supportAction.equals("skroc")||delta<0));
  Set<Integer> desc=new HashSet<>();desc.add(i);while(true){Set<Integer> next=new HashSet<>(desc);for(int e:edges)if(desc.contains(e/n))next.add(e%n);if(next.equals(desc))break;desc=next;}need(Collections.disjoint(parents,desc));
  List<String> supportNames=new ArrayList<>(),moved=new ArrayList<>();
  for(int j:parents){JSONObject p=parts.getJSONObject(j);String label=p.getString("name");if(c.supportName.equals("nogi"))need(label.startsWith("noga")||label.startsWith("nogi")||label.startsWith("leg"));else if(c.supportName.equals("wsporniki"))need(label.startsWith("wspornik")||label.startsWith("podpor")||label.startsWith("support"));if(c.floor)need(Math.abs(SketchParts060.bounds(p)[2][0])<=EPS);
   JSONArray size=p.getJSONArray("size"),pos=p.getJSONArray("position");double height=size.getDouble(2)+delta;need(height>=.015&&height<=4);size.put(2,height);pos.put(2,pos.getDouble(2)+delta/2);supportNames.add(label);}
  for(int j:desc){JSONObject p=parts.getJSONObject(j);JSONArray pos=p.getJSONArray("position");pos.put(2,pos.getDouble(2)+delta);moved.add(p.getString("name"));}
  r=CreativeProtocol.validate(r);parts=r.getJSONArray("parts");need(PartEdit067.graph(r).equals(edges)&&SketchEdit059.same(r.getJSONArray("materials"),old.getJSONArray("materials")));
  for(int j=0;j<n;j++){JSONObject a=before.getJSONObject(j),b=parts.getJSONObject(j);for(String k:new String[]{"name","shape","material","rotation","bevel"})need(SketchEdit059.same(a.get(k),b.get(k)));
   JSONArray sa=a.getJSONArray("size"),sb=b.getJSONArray("size"),pa=a.getJSONArray("position"),pb=b.getJSONArray("position");for(int k=0;k<2;k++)need(sa.getDouble(k)==sb.getDouble(k)&&pa.getDouble(k)==pb.getDouble(k));
   double[] az=SketchParts060.bounds(a)[2],bz=SketchParts060.bounds(b)[2];
   if(parents.contains(j))need(Math.abs(az[0]-bz[0])<EPS&&Math.abs(bz[1]-az[1]-delta)<EPS&&Math.abs(sb.getDouble(2)-sa.getDouble(2)-delta)<EPS);
   else if(desc.contains(j))need(SketchEdit059.same(sa,sb)&&Math.abs(bz[0]-az[0]-delta)<EPS&&Math.abs(bz[1]-az[1]-delta)<EPS);
   else need(SketchEdit059.same(a,b));
  }
  need(Math.abs(SketchParts060.bounds(parts.getJSONObject(i))[2][1]-newtop)<EPS);Collections.sort(supportNames);Collections.sort(moved);List<String[]> contacts=new ArrayList<>();for(int e:edges)contacts.add(new String[]{parts.getJSONObject(e/n).getString("name"),parts.getJSONObject(e%n).getString("name")});contacts.sort((a,b)->{int v=a[0].compareTo(b[0]);return v==0?a[1].compareTo(b[1]):v;});JSONArray cc=new JSONArray();for(String[] x:contacts)cc.put(new JSONArray().put(x[0]).put(x[1]));JSONArray ss=new JSONArray(),mm=new JSONArray();for(String x:supportNames)ss.put(x);for(String x:moved)mm.put(x);
  Revision out=new Revision();out.recipe=r;out.proof=new JSONObject().put("target",name).put("old_top_m",oldtop).put("new_top_m",newtop).put("delta_m",delta).put("supports",ss).put("moved",mm).put("contacts",cc);return out;
 }
 static AbsoluteModel064.Result build(File cache,Cmd c,JSONObject before)throws Exception{
  need(before!=null&&"local_blender".equals(before.optString("kind")));LocalBlender059.bytes(before);String previous=LocalBlender059.revision(before);need(previous!=null);Revision changed=revise(before.getJSONObject("recipe"),c);JSONObject e=changed.proof;
  AbsoluteModel064.Result out=AbsoluteModel064.pack(cache,changed.recipe);JSONObject proof=SceneHostCompiler068.verify(cache,out.archive,false);out.anchor.put("previous_sketch",previous).put("lift_support069",e.put("source_revision",previous).put("artifact_sha256",proof.getString("artifact_sha256")).put("model_invoked",false));
  out.answer=String.format(Locale.ROOT,"Ustawiłem górę części %s z %.2f na %.2f cm. Dopasowałem %d podpór i przesunąłem %d części wraz z wybraną. Grubości pozostałych części, materiały i wszystkie dotychczasowe kontakty zachowane. Sprawdziłem rzeczywisty GLB; ZIP zawiera nowy model i edytowalną receptę. Oryginał bez zmian; nie jest to ocena nośności.",e.getString("target"),e.getDouble("old_top_m")*100,e.getDouble("new_top_m")*100,e.getJSONArray("supports").length(),e.getJSONArray("moved").length());return out;
 }
}
