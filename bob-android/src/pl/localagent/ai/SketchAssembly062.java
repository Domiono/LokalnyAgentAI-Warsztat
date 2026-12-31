package pl.localagent.ai;
import java.io.File;
import java.util.*;
import java.util.regex.*;
import org.json.*;
final class SketchAssembly062{
 static final String LEAD="zbuduj szkic 3d z bryl:";
 static final String HELP="Podaj 2–8 brył. Np. „Zbuduj szkic 3D z brył: box podstawa 30x20x2 cm; walec słupek 3x3x15 cm na części podstawa 5 cm w lewo”.";
 static final String BAD="Nie utworzyłem szkicu: sprawdź nazwy, wymiary, podparcie i odstępy. Żadna część nie została zapisana.";
 static final Pattern BASE=Pattern.compile(SketchParts060.PART);
 static final Pattern ADD=Pattern.compile(SketchParts060.PART+" na czesci ([a-z0-9_-]{1,36})(?: "+SketchParts060.NUM+"\\s*(mm|cm|m) (w prawo|w lewo|do przodu|do tylu))?");
 static List<String[]> request(String text){
  String t=NaturalChat.fold(text).replaceAll("\\s+"," ").replaceAll("[ .!?]+$","");
  if(!t.startsWith(LEAD))return null;if(t.length()>1000)return Collections.emptyList();
  String[] rows=t.substring(LEAD.length()).trim().split(";",-1);if(rows.length<2||rows.length>8)return Collections.emptyList();
  List<String[]> out=new ArrayList<>();for(int i=0;i<rows.length;i++){Matcher m=(i==0?BASE:ADD).matcher(rows[i].trim());if(!m.matches())return Collections.emptyList();String[] a=new String[m.groupCount()];for(int j=0;j<a.length;j++)a[j]=m.group(j+1);out.add(a);}return out;
 }
 static double measure(String x,String u){return Double.parseDouble(x.replace(',','.'))/(u.equals("mm")?1000:u.equals("cm")?100:1);}
 static JSONObject build(List<String[]> rows)throws Exception{
  String[] first=rows.get(0),start=new String[first.length+1];start[0]="new";System.arraycopy(first,0,start,1,first.length);JSONObject result=SketchParts060.build(start,null);
  for(int i=1;i<rows.size();i++){String[] row=rows.get(i);String shape=row[0],name=row[1];double[] s={measure(row[2],row[5]),measure(row[3],row[5]),measure(row[4],row[5])};for(double v:s)if(v<.015||v>4)throw new IllegalArgumentException(BAD);
   JSONArray parts=result.getJSONArray("parts");JSONObject base=null;for(int j=0;j<parts.length();j++){JSONObject p=parts.getJSONObject(j);if(p.getString("name").equalsIgnoreCase(name))throw new IllegalArgumentException(BAD);if(p.getString("name").equals(row[6]))base=p;}
   if(base==null||!SketchResize060.flat(base))throw new IllegalArgumentException(BAD);
   JSONArray pos=base.getJSONArray("position");double x=pos.getDouble(0),y=pos.getDouble(1),z=pos.getDouble(2)+(base.getJSONArray("size").getDouble(2)+s[2])/2;
   if(row[7]!=null){double d=measure(row[7],row[8]);if(d<.001||d>4)throw new IllegalArgumentException(BAD);switch(row[9]){case "w prawo":x+=d;break;case "w lewo":x-=d;break;case "do przodu":y-=d;break;case "do tylu":y+=d;break;default:throw new IllegalArgumentException(BAD);}}
   JSONObject p=new JSONObject().put("name",name).put("shape",SketchParts060.shape(shape)).put("position",new JSONArray().put(x).put(y).put(z)).put("size",new JSONArray().put(s[0]).put(s[1]).put(s[2])).put("rotation",new JSONArray().put(0).put(0).put(0)).put("material",base.getString("material")).put("bevel",0);
   SketchClone061.checkPlacement(p,new JSONArray().put(base));SketchClone061.checkPlacement(p,parts);parts.put(p);result=CreativeProtocol.validate(result);
  }return result;
 }
 static SketchPreview059.Result handle(File previews,List<String[]> rows){if(rows.isEmpty())return new SketchPreview059.Result(HELP,null,null);try{
  JSONObject recipe=build(rows);JSONArray parts=recipe.getJSONArray("parts");List<String> names=new ArrayList<>();for(int i=0;i<parts.length();i++)names.add(parts.getJSONObject(i).getString("name"));
  return SketchPreview059.present(previews,recipe,"studio","Zbudowałem cały szkic w jednym kroku. Części: "+String.join(", ",names)+". Przybliżony podgląd brył; możesz dalej edytować każdą część.");
 }catch(Exception e){return new SketchPreview059.Result(BAD,null,null);}}
}
