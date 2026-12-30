package pl.localagent.ai;
import java.io.File;
import java.util.Locale;
import java.util.regex.*;
import org.json.*;
final class SketchMove061{
 static final String HELP="Podaj część i odległość, np. „Przesuń część noga szkicu 3D o 10 cm w prawo”.";
 static final String BAD="Nie przesunąłem części: nie potwierdziłem wolnego miejsca, podparcia lub braku obciążenia przez inną bryłę.";
 static final double EPS=1e-8;
 static final Pattern PAT=Pattern.compile("(?:przesun|przemiesc) czesc ([a-z0-9_-]{1,36}) (?:ostatniego )?szkicu 3d o "+SketchParts060.NUM+"\\s*(mm|cm|m) (w prawo|w lewo|do przodu|do tylu)");
 static String[] request(String text){
  String t=NaturalChat.fold(text).replaceAll("\\s+"," ").replaceAll("[ .!?]+$","");
  Matcher m=PAT.matcher(t);if(m.matches())return new String[]{m.group(1),m.group(2),m.group(3),m.group(4)};
  if((t.startsWith("przesun czesc ")||t.startsWith("przemiesc czesc "))&&t.contains("szkicu 3d"))return new String[]{"help"};return null;
 }
 static JSONObject moved(JSONObject source,String name,double distance,String dir)throws Exception{
  if(!Double.isFinite(distance)||distance<.001||distance>4)throw new IllegalArgumentException(BAD);
  JSONObject result=new JSONObject(CreativeProtocol.validate(source).toString());JSONArray parts=result.getJSONArray("parts"),others=new JSONArray();JSONObject p=null;
  for(int i=0;i<parts.length();i++){JSONObject q=parts.getJSONObject(i);if(q.getString("name").equalsIgnoreCase(name)){if(p!=null)throw new IllegalArgumentException(BAD);p=q;}else others.put(q);}
  if(p==null||!SketchResize060.flat(p))throw new IllegalArgumentException(BAD);
  double[][] original=SketchParts060.bounds(p);
  for(int i=0;i<others.length();i++){double[][] b=SketchParts060.bounds(others.getJSONObject(i));if(Math.abs(b[2][0]-original[2][1])<=EPS&&SketchResize060.overlap(original[0],b[0])>EPS&&SketchResize060.overlap(original[1],b[1])>EPS)throw new IllegalArgumentException(BAD);}
  JSONArray pos=p.getJSONArray("position");
  switch(dir){case "w prawo":pos.put(0,pos.getDouble(0)+distance);break;case "w lewo":pos.put(0,pos.getDouble(0)-distance);break;case "do przodu":pos.put(1,pos.getDouble(1)-distance);break;case "do tylu":pos.put(1,pos.getDouble(1)+distance);break;default:throw new IllegalArgumentException(BAD);}
  try{SketchClone061.checkPlacement(p,others);}catch(IllegalArgumentException ex){throw new IllegalArgumentException(BAD);}
  return CreativeProtocol.validate(result);
 }
 static String difference(JSONObject before,JSONObject after)throws Exception{
  JSONArray a=before.getJSONArray("parts"),b=after.getJSONArray("parts");
  if(!before.getString("name").equals(after.getString("name"))||!SketchEdit059.same(before.get("materials"),after.get("materials"))||a.length()!=b.length())return null;
  int i=-1;for(int j=0;j<a.length();j++)if(!SketchEdit059.same(a.get(j),b.get(j))){if(i!=-1)return null;i=j;}
  if(i<0)return null;JSONObject from=a.getJSONObject(i),to=b.getJSONObject(i);
  JSONArray p=from.getJSONArray("position"),q=to.getJSONArray("position");double dx=q.getDouble(0)-p.getDouble(0),dy=q.getDouble(1)-p.getDouble(1),dz=q.getDouble(2)-p.getDouble(2);
  if(Math.abs(dz)>EPS||(Math.abs(dx)>EPS)==(Math.abs(dy)>EPS))return null;
  String d=Math.abs(dx)>EPS?(dx>0?"w prawo":"w lewo"):(dy>0?"do tylu":"do przodu");double n=Math.abs(dx)>EPS?Math.abs(dx):Math.abs(dy);
  try{if(!SketchEdit059.same(moved(before,from.getString("name"),n,d),after))return null;}catch(Exception invalid){return null;}
  String cm=String.format(Locale.ROOT,"%.4f",n*100).replaceAll("0+$","").replaceAll("\\.$","").replace('.',',');
  return "Przesunięto część "+from.getString("name")+" o "+cm+" cm "+d.replace("tylu","tyłu")+".";
 }
 static SketchPreview059.Result handle(JSONArray history,File previews,String[] c){
  if(c.length==1)return new SketchPreview059.Result(HELP,null,null);
  JSONObject old=SketchPreview059.latest(history);if(old==null)return new SketchPreview059.Result(SketchPreview059.EMPTY,null,null);
  try{
   LocalBlender059.bytes(old);String previous=LocalBlender059.revision(old);JSONObject before=CreativeProtocol.validate(old.getJSONObject("recipe"));
   double divisor=c[2].equals("mm")?1000:c[2].equals("cm")?100:1;JSONObject after=moved(before,c[0],Double.parseDouble(c[1].replace(',','.'))/divisor,c[3]);
   String change=difference(before,after);if(change==null)return new SketchPreview059.Result(SketchPreview059.INVALID,null,null);
   SketchPreview059.Result r=SketchPreview059.present(previews,after,"studio",change+" Zachowałem pozostałe części i poprzednią wersję.");if(r.anchor!=null)r.anchor.put("previous_sketch",previous);return r;
  }catch(Exception e){return new SketchPreview059.Result(BAD,null,null);}
 }
}
