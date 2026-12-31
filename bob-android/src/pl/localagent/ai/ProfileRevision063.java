package pl.localagent.ai;
import java.io.*;
import java.util.*;
import java.util.regex.*;
import org.json.*;
final class ProfileRevision063{
 static final String BAD="Nie zmieniłem wysokości. Utwórz najpierw bryłę obrotową lub obrys w tej rozmowie; podaj wysokość 1–400 cm.";
 static Double request(String t,JSONObject a){
  String s=NaturalChat.fold(t).replaceAll("\\s+"," ").replaceAll("[ .!?]+$","");
  Matcher m=Pattern.compile("(?:zmien|ustaw) wysokosc( tej bryly| bryly)? (?:na|do) ([0-9]{1,3}(?:[.,][0-9]{1,2})?)\\s*cm").matcher(s);
  if(!m.matches())return null;
  if(m.group(1)==null&&(a==null||!Arrays.asList("lathe","polygon").contains(a.optString("profile_solid063"))))return null;
  return Double.parseDouble(m.group(2).replace(',','.'))/100;
 }
 static JSONObject latheAnchor(double[][] p)throws Exception{JSONArray rows=new JSONArray();for(double[] a:p)rows.put(GlbFit062.array(a));return new JSONObject().put("kind","local_chat_history").put("profile_solid063","lathe").put("points",rows);}
 static JSONObject polygonAnchor(GlbPolygon063.Cmd c)throws Exception{JSONArray rows=new JSONArray();for(long[] a:c.points)rows.put(new JSONArray().put(a[0]).put(a[1]));return new JSONObject().put("kind","local_chat_history").put("profile_solid063","polygon").put("points",rows).put("height",c.height);}
 static class Result{GlbFit062.Result model;JSONObject anchor;Result(GlbFit062.Result m,JSONObject a){model=m;anchor=a;}}
 static Result revise(File cache,JSONObject a,double h)throws Exception{
  if(a==null||!a.optString("kind").equals("local_chat_history")||!(h>=.01&&h<=4))throw new IOException(BAD);
  String kind=a.optString("profile_solid063");JSONArray p=a.getJSONArray("points");if(p.length()<2||p.length()>20)throw new IOException(BAD);
  if(kind.equals("lathe")){
   if(a.length()!=3||p.length()>12)throw new IOException(BAD);double[][] points=new double[p.length()][2];
   for(int i=0;i<p.length();i++){JSONArray row=p.getJSONArray(i);if(row.length()!=2||!(row.get(0) instanceof Number)||!(row.get(1) instanceof Number))throw new IOException(BAD);double y=row.getDouble(0),r=row.getDouble(1);if(!(y>=0&&y<=4&&r>=.01&&r<=2)||i==0&&y!=0||i>0&&y-points[i-1][0]<.001-1e-10)throw new IOException(BAD);points[i][0]=y;points[i][1]=r;}
   double H=points[points.length-1][0];if(H<=0)throw new IOException(BAD);for(double[] point:points)point[0]=point[0]/H*h;
   return new Result(GlbLathe063.build(cache,points),latheAnchor(points));
  }
  if(kind.equals("polygon")){
   if(a.length()!=4||!(a.get("height") instanceof Integer||a.get("height") instanceof Long)||a.getLong("height")<100||a.getLong("height")>40000)throw new IOException(BAD);
   List<long[]> points=new ArrayList<>();for(int i=0;i<p.length();i++){JSONArray row=p.getJSONArray(i);if(row.length()!=2)throw new IOException(BAD);for(int j=0;j<2;j++)if(!(row.get(j) instanceof Integer||row.get(j) instanceof Long))throw new IOException(BAD);points.add(new long[]{row.getLong(0),row.getLong(1)});}
   GlbPolygon063.Cmd c=new GlbPolygon063.Cmd(points,Math.round(h*10000));return new Result(GlbPolygon063.build(cache,c),polygonAnchor(c));
  }
  throw new IOException(BAD);
 }
}
