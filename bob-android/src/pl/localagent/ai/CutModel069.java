package pl.localagent.ai;
import java.io.*;
import java.util.*;
import java.util.regex.*;
import org.json.*;
final class CutModel069{
 static final String BAD="Nie wyciąłem otworu. Potrzebuję bieżącego własnego modelu z połączonych prostokątnych brył o jednym materiale, dokładnych wymiarów i położenia prostokątnego otworu przez grubość wskazanej części. Otwór musi omijać krawędzie i wszystkie podpory. Oryginał zachowany.";
 static final double EPS=PartEdit067.EPS;static final String N=NaturalComposition066.N;
 static final Pattern P=Pattern.compile("wytnij (?:w czesci |w )([a-z0-9_-]{1,32}) prostokatny otwor (?:o wymiarach )?("+N+")\\s*(?:x|×|na)\\s*("+N+") cm (na srodku|("+N+") cm (w prawo|w lewo|do przodu|do tylu) od srodka),? przez cala grubosc");
 static class Cmd{String name;double w,d,offset;int axis;}
 static Cmd request(String text){Matcher m=P.matcher(NaturalChat.fold(text).trim().replaceAll("\\s+"," ").replaceAll("[ .!?]+$",""));if(!m.matches())return null;Cmd c=new Cmd();c.name=m.group(1);c.w=AppendPart069.cm(m.group(2));c.d=AppendPart069.cm(m.group(3));if(m.group(5)!=null){String dir=m.group(6);c.axis=dir.equals("w prawo")||dir.equals("w lewo")?0:1;c.offset=AppendPart069.cm(m.group(5))*(dir.equals("w lewo")||dir.equals("do przodu")?-1:1);}return c;}
 static void need(boolean b)throws IOException{if(!b)throw new IOException(BAD);}
 static class Plan{JSONObject evidence;double expected,area;}
 static Plan plan(JSONArray parts,List<double[][]> bounds,List<SolidBoolean067.Op> ops,double expected,double area,Cmd c)throws Exception {
  int n=parts.length();need(n<=6&&c.w>=.015&&c.w<=4&&c.d>=.015&&c.d<=4);int i=LiftSupport069.find(parts,c.name);if(i<0){String name=c.name.equals("desce")?"deska":c.name.equals("plycie")?"plyta":NaturalComposition066.ALIASES.getOrDefault(c.name,c.name);i=LiftSupport069.find(parts,name);}need(i>=0);
  JSONObject p=parts.getJSONObject(i);double[][] b=bounds.get(i);JSONArray pos=p.getJSONArray("position");double[] center={pos.getDouble(0),pos.getDouble(1)};center[c.axis]+=c.offset;double h=p.getJSONArray("size").getDouble(2);double[] lo={center[0]-c.w/2,center[1]-c.d/2,b[2][0]},hi={center[0]+c.w/2,center[1]+c.d/2,b[2][1]};
  for(int k=0;k<2;k++)need(lo[k]-b[k][0]>=.015-EPS&&b[k][1]-hi[k]>=.015-EPS);
  for(int j=0;j<n;j++){if(i==j)continue;double[][] q=bounds.get(j);if(Math.min(hi[2],q[2][1])-Math.max(lo[2],q[2][0])<-EPS)continue;boolean clear=false;for(int k=0;k<2;k++)clear|=hi[k]+.015<=q[k][0]+EPS||lo[k]-.015>=q[k][1]-EPS;need(clear);}
  long[] a=new long[3],size=new long[3];for(int k=0;k<3;k++){a[k]=Math.round(lo[k]*10000);long z=Math.round(hi[k]*10000);size[k]=z-a[k];need(Math.abs(a[k]/10000.-lo[k])<EPS&&Math.abs(z/10000.-hi[k])<EPS);}
  double removed=c.w*c.d*h,newarea=area-2*c.w*c.d+2*(c.w+c.d)*h;need(removed>0&&expected>removed&&newarea>0);ops.add(new SolidBoolean067.Op(false,a,size));Plan out=new Plan();out.expected=expected-removed;out.area=newarea;out.evidence=new JSONObject().put("target",p.getString("name")).put("width_m",c.w).put("depth_m",c.d).put("thickness_m",h).put("center_m",GlbFit062.array(center)).put("removed_volume_m3",removed).put("clearance_m",.015).put("through",true);return out;
 }
}
