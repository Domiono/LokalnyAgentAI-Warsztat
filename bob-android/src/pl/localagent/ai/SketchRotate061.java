package pl.localagent.ai;
import java.io.File;
import java.util.Locale;
import java.util.regex.*;
import org.json.*;
final class SketchRotate061{
 static final String BAD="Nie obróciłem części: nie potwierdziłem wolnego miejsca, pełnego podparcia lub braku obciążenia przez inną bryłę.";
 static final String HELP="Podaj nazwę części i kąt, np. „Obróć część deska szkicu 3D o 45 stopni wokół pionu”.";
 static final double EPS=1e-8;
 static final Pattern PAT=Pattern.compile("(?:obroc|przekrec) czesc ([a-z0-9_-]{1,36}) (?:ostatniego )?szkicu 3d o (-?[0-9]{1,3}(?:[.,][0-9]{1,2})?)\\s*(?:stopni|stopnie|°)(?: wokol pionu)?");
 static String[] request(String text){
  String t=NaturalChat.fold(text).replaceAll("\\s+"," ").replaceAll("[ .!?]+$","");
  Matcher m=PAT.matcher(t);if(m.matches())return new String[]{m.group(1),m.group(2)};
  if((t.startsWith("obroc czesc ")||t.startsWith("przekrec czesc "))&&t.contains("szkicu 3d"))return new String[]{""};return null;
 }
 static double[][] yawBounds(JSONObject p)throws Exception{
  JSONArray size=p.getJSONArray("size"),pos=p.getJSONArray("position");double r=Math.toRadians(p.getJSONArray("rotation").getDouble(2)),c=Math.abs(Math.cos(r)),s=Math.abs(Math.sin(r));
  double x=size.getDouble(0),y=size.getDouble(1),z=size.getDouble(2);double[] h={(c*x+s*y)/2,(s*x+c*y)/2,z/2};double[][] b=new double[3][2];
  for(int j=0;j<3;j++){double v=pos.getDouble(j);b[j]=new double[]{v-h[j],v+h[j]};}return b;
 }
 static double wrap(double n){return ((n+180)%360+360)%360-180;}
 static JSONObject rotated(JSONObject source,String name,double delta)throws Exception{
  if(!Double.isFinite(delta)||Math.abs(delta)<.01||Math.abs(delta)>180)throw new IllegalArgumentException(BAD);
  JSONObject result=new JSONObject(CreativeProtocol.validate(source).toString());JSONArray parts=result.getJSONArray("parts"),others=new JSONArray();JSONObject p=null;
  for(int i=0;i<parts.length();i++){JSONObject q=parts.getJSONObject(i);if(q.getString("name").equalsIgnoreCase(name)){if(p!=null)throw new IllegalArgumentException(BAD);p=q;}else others.put(q);}
  if(p==null||!p.getString("shape").equals("box"))throw new IllegalArgumentException(BAD);
  JSONArray rot=p.getJSONArray("rotation");if(Math.abs(rot.getDouble(0))>EPS||Math.abs(rot.getDouble(1))>EPS)throw new IllegalArgumentException(BAD);
  double[][] original=yawBounds(p);
  for(int j=0;j<others.length();j++){double[][] a=SketchParts060.bounds(others.getJSONObject(j));if(Math.abs(a[2][0]-original[2][1])<=EPS&&SketchResize060.overlap(a[0],original[0])>EPS&&SketchResize060.overlap(a[1],original[1])>EPS)throw new IllegalArgumentException(BAD);}
  rot.put(2,wrap(rot.getDouble(2)+delta));double[][] b=yawBounds(p);double z=b[2][0];if(z<-EPS)throw new IllegalArgumentException(BAD);
  boolean grounded=Math.abs(z)<=EPS;
  for(int j=0;j<others.length();j++){
   JSONObject q=others.getJSONObject(j);double[][] a=SketchParts060.bounds(q);
   if(SketchResize060.overlap(a[0],b[0])>EPS&&SketchResize060.overlap(a[1],b[1])>EPS&&SketchResize060.overlap(a[2],b[2])>EPS)throw new IllegalArgumentException(BAD);
   if(!SketchResize060.flat(q)||Math.abs(a[2][1]-z)>EPS)continue;
   JSONArray pos=q.getJSONArray("position"),size=q.getJSONArray("size");double ox=pos.getDouble(0),oy=pos.getDouble(1),hx=size.getDouble(0)/2-q.getDouble("bevel"),hy=size.getDouble(1)/2-q.getDouble("bevel");if(Math.min(hx,hy)<=EPS)continue;
   if(q.getString("shape").equals("box"))grounded|=b[0][0]>=ox-hx-EPS&&b[0][1]<=ox+hx+EPS&&b[1][0]>=oy-hy-EPS&&b[1][1]<=oy+hy+EPS;
   else {boolean inside=true;for(double x:b[0])for(double y:b[1])inside&=Math.pow((x-ox)/hx,2)+Math.pow((y-oy)/hy,2)<=1+EPS;grounded|=inside;}
  }
  if(!grounded)throw new IllegalArgumentException(BAD);return CreativeProtocol.validate(result);
 }
 static String deg(double x){return String.format(Locale.ROOT,"%.2f",x).replaceAll("0+$","").replaceAll("\\.$","").replace('.',',');}
 static String difference(JSONObject before,JSONObject after)throws Exception{
  JSONArray a=before.getJSONArray("parts"),b=after.getJSONArray("parts");
  if(!before.getString("name").equals(after.getString("name"))||!SketchEdit059.same(before.get("materials"),after.get("materials"))||a.length()!=b.length())return null;
  int i=-1;for(int j=0;j<a.length();j++)if(!SketchEdit059.same(a.get(j),b.get(j))){if(i!=-1)return null;i=j;}
  if(i<0)return null;JSONObject from=a.getJSONObject(i),to=b.getJSONObject(i);double x=from.getJSONArray("rotation").getDouble(2),y=to.getJSONArray("rotation").getDouble(2);
  try{if(!SketchEdit059.same(rotated(before,from.getString("name"),wrap(y-x)),after))return null;}catch(Exception e){return null;}
  return "Obrócono część "+from.getString("name")+" wokół pionu: "+deg(x)+"° → "+deg(y)+"°.";
 }
 static SketchPreview059.Result handle(JSONArray history,File previews,String[] c){
  if(c[0].isEmpty())return new SketchPreview059.Result(HELP,null,null);
  JSONObject old=SketchPreview059.latest(history);if(old==null)return new SketchPreview059.Result(SketchPreview059.EMPTY,null,null);
  try{LocalBlender059.bytes(old);String previous=LocalBlender059.revision(old);JSONObject before=CreativeProtocol.validate(old.getJSONObject("recipe")),after=rotated(before,c[0],Double.parseDouble(c[1].replace(',','.')));
   String change=difference(before,after);if(change==null)return new SketchPreview059.Result(SketchPreview059.INVALID,null,null);
   SketchPreview059.Result r=SketchPreview059.present(previews,after,"studio",change+" Zachowałem pozostałe części i poprzednią wersję.");if(r.anchor!=null)r.anchor.put("previous_sketch",previous);return r;
  }catch(Exception e){return new SketchPreview059.Result(BAD,null,null);}
 }
}
