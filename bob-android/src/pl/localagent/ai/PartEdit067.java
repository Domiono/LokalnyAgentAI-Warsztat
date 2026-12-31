package pl.localagent.ai;
import java.io.*;
import java.util.*;
import java.util.regex.*;
import org.json.*;
final class PartEdit067 {
 static final String BAD="Nie zmieniłem części modelu. Wskaż nazwę części w aktualnym własnym modelu 3D z opisu lub układu. Sprawdzam kontakty płaskich brył, wymiary i przenikanie; nie zmieniam podpory, jeśli spowoduje to utratę kontaktu innej części. Oryginał bez zmian.";
 static final double EPS=1e-7;
 static final String N="([0-9]{1,3}(?:[.,][0-9]{1,2})?)";
 static final Pattern SIZE=Pattern.compile("(?:zmien|ustaw) (szerokosc|glebokosc|wysokosc) (?:czesci|elementu) ([a-z0-9_-]{1,32}) na "+N+" cm"),MOVE=Pattern.compile("przesun (?:czesc|element) ([a-z0-9_-]{1,32}) o "+N+" cm (w prawo|w lewo|do przodu|do tylu)");
 static class Cmd{boolean move;String name;int axis;double value;}
 static Cmd request(String text){
  String t=NaturalChat.fold(text).trim().replaceAll("\\s+"," ").replaceAll("[ .!?]+$","");
  Matcher m=SIZE.matcher(t);Cmd c=new Cmd();
  if(m.matches()){c.name=m.group(2);c.axis=Arrays.asList("szerokosc","glebokosc","wysokosc").indexOf(m.group(1));c.value=Double.parseDouble(m.group(3).replace(',','.'))/100;return c;}
  m=MOVE.matcher(t);if(!m.matches())return null;c.move=true;c.name=m.group(1);String direction=m.group(3);c.axis=direction.startsWith("w ")?0:1;c.value=Double.parseDouble(m.group(2).replace(',','.'))/100*(direction.equals("w lewo")||direction.equals("do przodu")?-1:1);return c;
 }
 static void need(boolean b)throws IOException{if(!b)throw new IOException(BAD);}
 static boolean contain(double[][] x,double[][] y){for(int k=0;k<2;k++)if(x[k][0]>y[k][0]+EPS||x[k][1]<y[k][1]-EPS)return false;return true;}
 static double overlap(double[] a,double[] b){return Math.min(a[1],b[1])-Math.max(a[0],b[0]);}
 static Set<Integer> graph(JSONObject r)throws Exception{
  JSONArray p=r.getJSONArray("parts");int n=p.length();double[][][] b=new double[n][][];for(int i=0;i<n;i++)b[i]=SketchParts060.bounds(p.getJSONObject(i));
  Set<Integer> edges=new HashSet<>();
  for(int i=0;i<n;i++){
   JSONObject pi=p.getJSONObject(i);String shape=pi.getString("shape");double[][] x=b[i];need(Arrays.asList("box","cylinder").contains(shape)&&pi.getDouble("bevel")==0&&x[2][0]>=-EPS&&x[2][1]<=4+EPS);
   for(int k=0;k<3;k++){need(Math.abs(pi.getJSONArray("rotation").getDouble(k))<=EPS&&pi.getJSONArray("size").getDouble(k)>=.015&&pi.getJSONArray("size").getDouble(k)<=4);if(k<2)need(Math.abs(x[k][0])<=4+EPS&&Math.abs(x[k][1])<=4+EPS);}
   for(int j=0;j<n;j++){if(j==i)continue;double[][] y=b[j];need(!(overlap(x[0],y[0])>EPS&&overlap(x[1],y[1])>EPS&&overlap(x[2],y[2])>EPS));
    if(Math.abs(x[2][1]-y[2][0])>EPS||overlap(x[0],y[0])<=EPS||overlap(x[1],y[1])<=EPS)continue;
    need(shape.equals("box")&&contain(x,y)||p.getJSONObject(j).getString("shape").equals("box")&&contain(y,x));edges.add(i*n+j);
   }
  }
  for(int j=0;j<n;j++){if(b[j][2][0]<=EPS)continue;boolean supported=false;for(int e:edges)if(e%n==j){supported=true;break;}need(supported);}
  return edges;
 }
 static class Revision{JSONObject recipe;int moved;}
 static Revision revise(JSONObject source,Cmd c)throws Exception{
  JSONObject r=CreativeProtocol.validate(source);need(Arrays.asList("model_z_opisu","model_z_ukladu","wlasny_model_wymiarowy","wlasny_szkic").contains(r.getString("name")));JSONArray p=r.getJSONArray("parts");int n=p.length(),i=-1;
  need(n>=1&&n<=12);for(int k=0;k<n;k++)if(p.getJSONObject(k).getString("name").equals(c.name))i=k;need(i>=0);
  Set<Integer> edges=graph(r),desc=new HashSet<>();desc.add(i);
  while(true){Set<Integer> next=new HashSet<>(desc);for(int e:edges)if(desc.contains(e/n))next.add(e%n);if(next.equals(desc))break;desc=next;}
  JSONObject target=p.getJSONObject(i);JSONArray size=target.getJSONArray("size"),pos=target.getJSONArray("position");double delta=c.move?c.value:c.value-size.getDouble(c.axis);
  need(Math.abs(delta)>EPS&&Math.abs(delta)<=4&&(c.move||c.value>=.015&&c.value<=4));
  if(!c.move){need(!target.getString("shape").equals("cylinder")||c.axis==2);size.put(c.axis,c.value);if(c.axis==2)pos.put(2,pos.getDouble(2)+delta/2);else{desc.clear();desc.add(i);}}
  if(c.move||c.axis==2)for(int j:desc)if(j!=i||c.move){JSONArray pp=p.getJSONObject(j).getJSONArray("position");pp.put(c.axis,pp.getDouble(c.axis)+delta);}
  r=CreativeProtocol.validate(r);need(graph(r).equals(edges)&&SketchEdit059.same(r.getJSONArray("materials"),source.getJSONArray("materials")));
  Revision out=new Revision();out.recipe=r;out.moved=desc.size()-1;return out;
 }
 static AbsoluteModel064.Result build(File cache,Cmd c,JSONObject before)throws Exception{
  LocalBlender059.bytes(before);String previous=LocalBlender059.revision(before);Revision changed=revise(before.getJSONObject("recipe"),c);
  String desc="Zmieniłem część "+c.name+". Zachowałem materiały i pierwotne kontakty płaskich części; "+changed.moved+" części zależnych przesunąłem razem z nią.";
  AbsoluteModel064.Result out=PresetLocal066.build(cache,changed.recipe,desc);out.anchor.put("previous_sketch",previous);return out;
 }
}
