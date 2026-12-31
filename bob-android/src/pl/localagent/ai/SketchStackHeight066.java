package pl.localagent.ai;
import java.io.*;
import java.util.*;
import java.util.regex.*;
import org.json.*;
final class SketchStackHeight066 {
 static final double EPS=1e-8;
 static final String BAD="Nie zmieniłem wysokości stosu. Wymagam nierotowanych brył, jednoznacznego pełnego podparcia, wolnego miejsca i wysokości 1,5–400 cm. Poprzedni szkic bez zmian.",HELP="Wpisz np. „Zmień wysokość części kolumna szkicu 3D na 45 cm wraz z podpartymi częściami”.";
 static final Pattern PAT=Pattern.compile("(?:zmien|ustaw) wysokosc czesci ([a-z0-9_-]{1,36}) (?:ostatniego )?szkicu 3d na "+SketchParts060.NUM+"\\s*(mm|cm|m) wraz z podpartymi czesciami");
 static String[] request(String text){String t=NaturalChat.fold(text).replaceAll("\\s+"," ").replaceAll("[ .!?]+$","");Matcher m=PAT.matcher(t);if(m.matches())return new String[]{m.group(1),m.group(2),m.group(3)};if((t.startsWith("zmien wysokosc czesci")||t.startsWith("ustaw wysokosc czesci"))&&t.contains("wraz z podpartymi"))return new String[0];return null;}
 static void need(boolean b)throws IOException{if(!b)throw new IOException(BAD);}
 static double overlap(double[] a,double[] b){return Math.min(a[1],b[1])-Math.max(a[0],b[0]);}
 static int[] graph(JSONArray parts)throws Exception{
  int n=parts.length();double[][][] bb=new double[n][][];for(int i=0;i<n;i++){JSONObject p=parts.getJSONObject(i);need(!SketchParts060.rotated(p)&&p.getDouble("bevel")<=EPS);bb[i]=SketchParts060.bounds(p);}
  int[] parents=new int[n];for(int i=0;i<n;i++){double[][] b=bb[i];need(b[2][0]>=-EPS);for(double[] row:b)for(double v:row)need(Math.abs(v)<=4+EPS);
   for(int j=0;j<i;j++)need(!(overlap(b[0],bb[j][0])>EPS&&overlap(b[1],bb[j][1])>EPS&&overlap(b[2],bb[j][2])>EPS));
   if(Math.abs(b[2][0])<=EPS){parents[i]=-1;continue;}
   int p=-1;for(int j=0;j<n;j++)if(i!=j&&Math.abs(b[2][0]-bb[j][2][1])<=EPS&&overlap(b[0],bb[j][0])>EPS&&overlap(b[1],bb[j][1])>EPS){need(p==-1);p=j;}
   need(p!=-1);JSONObject q=parts.getJSONObject(p);String shape=q.getString("shape");need(shape.equals("box")||shape.equals("cylinder"));
   if(shape.equals("box")){for(int k=0;k<2;k++)need(b[k][0]>=bb[p][k][0]-EPS&&b[k][1]<=bb[p][k][1]+EPS);}
   else{JSONArray pos=q.getJSONArray("position"),size=q.getJSONArray("size");double sum=0;for(int k=0;k<2;k++){double d=Math.max(Math.abs(b[k][0]-pos.getDouble(k)),Math.abs(b[k][1]-pos.getDouble(k)))/(size.getDouble(k)/2);sum+=d*d;}need(sum<=1+EPS);}
   parents[i]=p;
  }return parents;
 }
 static class Edit{JSONObject recipe;int moved;Edit(JSONObject r,int m){recipe=r;moved=m;}}
 static Edit resized(JSONObject source,String name,double height)throws Exception{
  JSONObject r=new JSONObject(CreativeProtocol.validate(source).toString());JSONArray parts=r.getJSONArray("parts");need(Double.isFinite(height)&&height>=.015&&height<=4);
  int i=-1;for(int k=0;k<parts.length();k++)if(parts.getJSONObject(k).getString("name").equalsIgnoreCase(name)){need(i==-1);i=k;}need(i>=0);JSONObject p=parts.getJSONObject(i);need(Arrays.asList("box","cylinder").contains(p.getString("shape")));
  JSONArray size=p.getJSONArray("size"),pos=p.getJSONArray("position");double delta=height-size.getDouble(2);need(Math.abs(delta)>EPS);
  int[] old=graph(parts);Set<Integer> moved=new HashSet<>();moved.add(i);boolean changed;do{changed=false;for(int j=0;j<old.length;j++)if(moved.contains(old[j])&&moved.add(j))changed=true;}while(changed);
  need(moved.size()>=2);size.put(2,height);pos.put(2,pos.getDouble(2)+delta/2);for(int j:moved)if(j!=i){JSONArray xyz=parts.getJSONObject(j).getJSONArray("position");xyz.put(2,xyz.getDouble(2)+delta);}need(Arrays.equals(graph(parts),old));return new Edit(CreativeProtocol.validate(r),moved.size()-1);
 }
 static String difference(JSONObject before,JSONObject after)throws Exception{
  JSONArray a=before.getJSONArray("parts"),b=after.getJSONArray("parts");if(!before.getString("name").equals(after.getString("name"))||!SketchEdit059.same(before.get("materials"),after.get("materials"))||a.length()!=b.length())return null;
  int i=-1;for(int k=0;k<a.length();k++)if(!SketchEdit059.same(a.getJSONObject(k).get("size"),b.getJSONObject(k).get("size"))){if(i!=-1)return null;i=k;}if(i<0)return null;
  JSONObject p=a.getJSONObject(i),q=b.getJSONObject(i);try{Edit e=resized(before,p.getString("name"),q.getJSONArray("size").getDouble(2));if(SketchEdit059.same(e.recipe,after))return "Zmieniono wysokość części "+p.getString("name")+" i przesunięto "+e.moved+" podpartych części.";}catch(Exception invalid){}return null;
 }
 static AbsoluteModel064.Result build(JSONArray history,File cache,String[] c)throws Exception{
  JSONObject a=SketchPreview059.latest(history);need(a!=null);LocalBlender059.bytes(a);String prior=LocalBlender059.revision(a);need(prior!=null);
  double div=c[2].equals("mm")?1000:c[2].equals("cm")?100:1;Edit e=resized(a.getJSONObject("recipe"),c[0],Double.parseDouble(c[1].replace(',','.'))/div);
  AbsoluteModel064.Result result=AbsoluteModel064.pack(cache,e.recipe);result.anchor.put("previous_sketch",prior);result.answer="Zmieniłem wysokość części "+c[0]+" i przesunąłem "+e.moved+" podpartych części zachowując ich geometryczny kontakt. Inne części i poprzedni szkic bez zmian. Nowy GLB i edytowalna recepta w ZIP; nie jest to sprawdzenie nośności.";return result;
 }
}
