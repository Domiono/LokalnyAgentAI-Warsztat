package pl.localagent.ai;
import java.io.File;
import java.util.regex.*;
import org.json.*;
final class SketchClone061{
 static final String HELP="Podaj część, nową nazwę i odległość, np. „Powiel część noga szkicu 3D jako noga2 20 cm w prawo”.";
 static final String BAD="Nie powieliłem części: nie potwierdziłem wolnego miejsca, podparcia lub poprawnej nazwy i odległości.";
 static final double EPS=1e-8;
 static final Pattern PAT=Pattern.compile("(?:powiel|skopiuj) czesc ([a-z0-9_-]{1,36}) (?:ostatniego )?szkicu 3d jako ([a-z0-9_-]{1,36}) "+SketchParts060.NUM+"\\s*(mm|cm|m) (w prawo|w lewo|do przodu|do tylu)");
 static String[] request(String text){
  String t=NaturalChat.fold(text).replaceAll("\\s+"," ").replaceAll("[ .!?]+$","");
  Matcher m=PAT.matcher(t);
  if(m.matches())return new String[]{m.group(1),m.group(2),m.group(3),m.group(4),m.group(5)};
  if((t.startsWith("powiel czesc ")||t.startsWith("skopiuj czesc "))&&t.contains("szkicu 3d"))return new String[]{"help"};
  return null;
 }
 static void checkPlacement(JSONObject p,JSONArray parts)throws Exception{
  double[][] b=SketchParts060.bounds(p);double z=b[2][0];if(z<-EPS)throw new IllegalArgumentException(BAD);
  boolean grounded=Math.abs(z)<=EPS;
  for(int i=0;i<parts.length();i++){
   JSONObject other=parts.getJSONObject(i);double[][] ob=SketchParts060.bounds(other);
   if(SketchResize060.overlap(b[0],ob[0])>EPS&&SketchResize060.overlap(b[1],ob[1])>EPS&&SketchResize060.overlap(b[2],ob[2])>EPS)throw new IllegalArgumentException(BAD);
   if(!SketchResize060.flat(other)||Math.abs(ob[2][1]-z)>EPS)continue;
   JSONArray op=other.getJSONArray("position"),os=other.getJSONArray("size");
   double ox=op.getDouble(0),oy=op.getDouble(1),hx=os.getDouble(0)/2-other.getDouble("bevel"),hy=os.getDouble(1)/2-other.getDouble("bevel");
   if(hx<=EPS||hy<=EPS)continue;
   if(other.getString("shape").equals("box"))grounded|=b[0][0]>=ox-hx-EPS&&b[0][1]<=ox+hx+EPS&&b[1][0]>=oy-hy-EPS&&b[1][1]<=oy+hy+EPS;
   else{boolean inside=true;for(double x:b[0])for(double y:b[1])inside&=Math.pow((x-ox)/hx,2)+Math.pow((y-oy)/hy,2)<=1+EPS;grounded|=inside;}
  }
  if(!grounded)throw new IllegalArgumentException(BAD);
 }
 static JSONObject cloned(JSONObject source,String name,String newname,double distance,String dir)throws Exception{
  if(!Double.isFinite(distance)||distance<.001||distance>4||!newname.matches("[a-z0-9_-]{1,36}"))throw new IllegalArgumentException(BAD);
  JSONObject result=new JSONObject(CreativeProtocol.validate(source).toString());JSONArray parts=result.getJSONArray("parts");
  JSONObject selected=null;for(int i=0;i<parts.length();i++){
   JSONObject p=parts.getJSONObject(i);
   if(p.getString("name").equalsIgnoreCase(newname))throw new IllegalArgumentException(BAD);
   if(p.getString("name").equalsIgnoreCase(name)){if(selected!=null)throw new IllegalArgumentException(BAD);selected=p;}
  }
  if(selected==null||!SketchResize060.flat(selected))throw new IllegalArgumentException(BAD);
  JSONObject p=new JSONObject(selected.toString()).put("name",newname);JSONArray pos=p.getJSONArray("position");
  switch(dir){case "w prawo":pos.put(0,pos.getDouble(0)+distance);break;case "w lewo":pos.put(0,pos.getDouble(0)-distance);break;case "do przodu":pos.put(1,pos.getDouble(1)-distance);break;case "do tylu":pos.put(1,pos.getDouble(1)+distance);break;default:throw new IllegalArgumentException(BAD);}
  checkPlacement(p,parts);parts.put(p);return CreativeProtocol.validate(result);
 }
 static SketchPreview059.Result handle(JSONArray history,File previews,String[] c){
  if(c.length==1)return new SketchPreview059.Result(HELP,null,null);
  JSONObject old=SketchPreview059.latest(history);if(old==null)return new SketchPreview059.Result(SketchPreview059.EMPTY,null,null);
  try{
   LocalBlender059.bytes(old);String previous=LocalBlender059.revision(old);
   double divisor=c[3].equals("mm")?1000:c[3].equals("cm")?100:1;
   JSONObject after=cloned(old.getJSONObject("recipe"),c[0],c[1],Double.parseDouble(c[2].replace(',','.'))/divisor,c[4]);
   JSONArray parts=after.getJSONArray("parts");StringBuilder names=new StringBuilder();for(int i=0;i<parts.length();i++){if(i>0)names.append(", ");names.append(parts.getJSONObject(i).getString("name"));}
   SketchPreview059.Result r=SketchPreview059.present(previews,after,"studio","Powieliłem część "+c[0]+" jako "+c[1]+", "+c[2]+" "+c[3]+" "+c[4].replace("tylu","tyłu")+". Zachowałem pozostałe części i materiał. Części: "+names+".");
   if(r.anchor!=null)r.anchor.put("previous_sketch",previous);return r;
  }catch(Exception e){return new SketchPreview059.Result(BAD,null,null);}
 }
}
