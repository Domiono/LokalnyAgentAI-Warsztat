package pl.localagent.ai;
import java.io.File;
import java.util.*;
import java.util.regex.*;
import org.json.*;
final class SketchCorners061{
 static final String BAD="Nie rozstawiłem części: nie potwierdziłem czterech wolnych miejsc, pełnego podparcia, nazwy lub marginesu.";
 static final String HELP="Podaj część, płaską podstawę i margines, np. „Rozstaw część slupek szkicu 3D w czterech narożnikach części podstawa z marginesem 5 cm”.";
 static final double EPS=1e-8;
 static final Pattern PAT=Pattern.compile("rozstaw czesc ([a-z0-9_-]{1,34}) (?:ostatniego )?szkicu 3d w czterech naroznikach czesci ([a-z0-9_-]{1,36}) z marginesem "+SketchParts060.NUM+"\\s*(mm|cm|m)");
 static String[] request(String text){
  String t=NaturalChat.fold(text).replaceAll("\\s+"," ").replaceAll("[ .!?]+$","");
  Matcher m=PAT.matcher(t);if(m.matches())return new String[]{m.group(1),m.group(2),m.group(3),m.group(4)};
  if(t.startsWith("rozstaw czesc ")&&t.contains("szkicu 3d"))return new String[]{""};return null;
 }
 static JSONObject arranged(JSONObject source,String name,String base,double margin)throws Exception{
  if(!Double.isFinite(margin)||margin<0||margin>4||name.length()>34)throw new IllegalArgumentException(BAD);
  JSONObject r=new JSONObject(CreativeProtocol.validate(source).toString());JSONArray parts=r.getJSONArray("parts"),others=new JSONArray();
  if(parts.length()>37)throw new IllegalArgumentException(BAD);int ix=-1;JSONObject p=null,q=null;
  for(int j=0;j<parts.length();j++){JSONObject o=parts.getJSONObject(j);if(o.getString("name").equalsIgnoreCase(name)){if(p!=null)throw new IllegalArgumentException(BAD);p=o;ix=j;}else others.put(o);if(o.getString("name").equalsIgnoreCase(base)){if(q!=null)throw new IllegalArgumentException(BAD);q=o;}}
  if(p==null||q==null||p==q||!SketchResize060.flat(p)||!q.getString("shape").equals("box")||!SketchResize060.flat(q))throw new IllegalArgumentException(BAD);
  double[][] before=SketchParts060.bounds(p),b=SketchParts060.bounds(q);
  if(Math.abs(before[2][0]-b[2][1])>EPS)throw new IllegalArgumentException(BAD);
  for(int j=0;j<others.length();j++){double[][] a=SketchParts060.bounds(others.getJSONObject(j));if(Math.abs(a[2][0]-before[2][1])<=EPS&&SketchResize060.overlap(a[0],before[0])>EPS&&SketchResize060.overlap(a[1],before[1])>EPS)throw new IllegalArgumentException(BAD);}
  JSONArray ps=p.getJSONArray("size"),qs=q.getJSONArray("size"),qp=q.getJSONArray("position");double hx=qs.getDouble(0)/2-ps.getDouble(0)/2-margin-q.getDouble("bevel"),hy=qs.getDouble(1)/2-ps.getDouble(1)/2-margin-q.getDouble("bevel");
  if(Math.min(hx,hy)<=EPS)throw new IllegalArgumentException(BAD);
  String n=p.getString("name");String[] names={n,n+"_2",n+"_3",n+"_4"};for(String nm:names)for(int j=0;j<others.length();j++)if(nm.equalsIgnoreCase(others.getJSONObject(j).getString("name")))throw new IllegalArgumentException(BAD);
  double[][] corners={{-hx,-hy},{hx,-hy},{-hx,hy},{hx,hy}};
  for(int j=0;j<4;j++){JSONObject item=new JSONObject(p.toString()).put("name",names[j]);JSONArray pos=item.getJSONArray("position");pos.put(0,qp.getDouble(0)+corners[j][0]);pos.put(1,qp.getDouble(1)+corners[j][1]);try{SketchClone061.checkPlacement(item,others);}catch(IllegalArgumentException ex){throw new IllegalArgumentException(BAD);}
   others.put(item);if(j==0)parts.put(ix,item);else parts.put(item);
  }return CreativeProtocol.validate(r);
 }
 static String difference(JSONObject before,JSONObject after)throws Exception{
  JSONArray a=before.getJSONArray("parts"),b=after.getJSONArray("parts");if(!before.getString("name").equals(after.getString("name"))||!SketchEdit059.same(before.get("materials"),after.get("materials"))||b.length()!=a.length()+3)return null;
  String tail=b.getJSONObject(b.length()-3).getString("name");if(!tail.endsWith("_2"))return null;String name=tail.substring(0,tail.length()-2);JSONObject p=null,first=null;
  for(int j=0;j<a.length();j++)if(name.equals(a.getJSONObject(j).getString("name")))p=a.getJSONObject(j);
  for(int j=0;j<a.length();j++)if(name.equals(b.getJSONObject(j).getString("name")))first=b.getJSONObject(j);
  if(p==null||first==null)return null;
  for(int j=0;j<a.length();j++){JSONObject q=a.getJSONObject(j);if(q==p||!q.getString("shape").equals("box")||!SketchResize060.flat(q))continue;
   double margin=first.getJSONArray("position").getDouble(0)-(q.getJSONArray("position").getDouble(0)-q.getJSONArray("size").getDouble(0)/2+p.getJSONArray("size").getDouble(0)/2+q.getDouble("bevel"));
   if(margin<0&&margin>-EPS)margin=0;
   try{if(SketchEdit059.same(arranged(before,name,q.getString("name"),margin),after)){String cm=String.format(Locale.ROOT,"%.4f",margin*100).replaceAll("0+$","").replaceAll("\\.$","").replace('.',',');return "Rozstawiono część "+name+" w czterech narożnikach "+q.getString("name")+", margines "+cm+" cm.";}}catch(Exception e){}
  }return null;
 }
 static SketchPreview059.Result handle(JSONArray history,File previews,String[] c){
  if(c[0].isEmpty())return new SketchPreview059.Result(HELP,null,null);
  JSONObject old=SketchPreview059.latest(history);if(old==null)return new SketchPreview059.Result(SketchPreview059.EMPTY,null,null);
  try{LocalBlender059.bytes(old);String previous=LocalBlender059.revision(old);JSONObject before=CreativeProtocol.validate(old.getJSONObject("recipe"));
   double divisor=c[3].equals("mm")?1000:c[3].equals("cm")?100:1;JSONObject after=arranged(before,c[0],c[1],Double.parseDouble(c[2].replace(',','.'))/divisor);String change=difference(before,after);
   if(change==null)return new SketchPreview059.Result(SketchPreview059.INVALID,null,null);
   SketchPreview059.Result r=SketchPreview059.present(previews,after,"studio",change+" Zachowałem materiał, inne części i poprzednią wersję.");if(r.anchor!=null)r.anchor.put("previous_sketch",previous);return r;
  }catch(Exception e){return new SketchPreview059.Result(BAD,null,null);}
 }
}
