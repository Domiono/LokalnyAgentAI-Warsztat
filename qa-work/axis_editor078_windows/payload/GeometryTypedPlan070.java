package pl.localagent.ai;
import java.io.IOException;
import java.math.BigDecimal;
import java.nio.charset.StandardCharsets;
import java.util.*;
/** Closed form selections; no arbitrary JSON/code or model authority. */
final class GeometryTypedPlan070 {
 enum Form{BOX,SPHERE,CYLINDER}
 enum Op{BASE,UNION,DIFFERENCE,INTERSECTION}
 static void need(boolean b,String why)throws IOException{if(!b)throw new IOException(why);}
 static double finite(double x,double lo,double hi)throws IOException{need(Double.isFinite(x)&&x>=lo&&x<=hi,"Wartość poza zakresem.");return x;}
 static String n(double x){return BigDecimal.valueOf(x).stripTrailingZeros().toPlainString();}
 static String vec(double[] a){return "["+n(a[0])+","+n(a[1])+","+n(a[2])+"]";}
 static double[] cm(double[] a,double lo,double hi)throws IOException{need(a!=null&&a.length==3,"Trzy wymiary.");double[] b=new double[3];for(int i=0;i<3;i++)b[i]=finite(a[i],lo,hi)/100.0;return b;}
 static final class Part{
  final Form form;final Op op;private final double[] dimensions,center;final int axis;
  Part(Form f,Op o,double[] d,double[] c)throws IOException{this(f,o,d,c,2);}
  Part(Form f,Op o,double[] d,double[] c,int axis)throws IOException{
   need(f!=null&&o!=null,"Wybierz bryłę i działanie.");need(axis==2||(axis==0||axis==1)&&f==Form.CYLINDER&&(o==Op.DIFFERENCE||o==Op.BASE),"Oś walca.");this.axis=axis;form=f;op=o;center=cm(c,-500,500);
   need(d!=null&&d.length==3,"Trzy pola wymiarów.");need(axis==2||o!=Op.BASE||d[1]==d[2],"Walec bazowy wymaga równych promieni.");dimensions=new double[3];
   if(f==Form.BOX){for(int i=0;i<3;i++)dimensions[i]=finite(d[i],.5,500)/100.0;}
   else if(f==Form.SPHERE){dimensions[0]=finite(d[0],.5,250)/100.0;need(d[1]==0&&d[2]==0,"Kula ma tylko promień.");}
   else{dimensions[0]=finite(d[0],.5,500)/100.0;dimensions[1]=finite(d[1],.5,250)/100.0;dimensions[2]=finite(d[2],0,250)/100.0;}
  }
  String shape(){String s;
   if(form==Form.BOX)s="{\"op\":\"box\",\"size\":"+vec(dimensions)+"}";
   else if(form==Form.SPHERE)s="{\"op\":\"sphere\",\"radius\":"+n(dimensions[0])+",\"segments\":32}";
   else s="{\"height\":"+n(dimensions[0])+",\"op\":\"cylinder\",\"radiusHigh\":"+n(dimensions[2])+",\"radiusLow\":"+n(dimensions[1])+",\"segments\":64}";
   if(axis!=2)s="{\"op\":\"rotate\",\"shape\":"+s+",\"value\":"+(axis==0?"[0,90,0]":"[-90,0,0]")+"}";
   if(center[0]!=0||center[1]!=0||center[2]!=0)s="{\"op\":\"translate\",\"shape\":"+s+",\"value\":"+vec(center)+"}";
   return s;
  }
  int cost(){return form==Form.BOX?12:form==Form.SPHERE?2048:256;}
  String summary(){String f=form==Form.BOX?"Prostopadłościan (X/Y/Z)":form==Form.SPHERE?"Kula (promień)":"Walec/stożek (wysokość/promienie dolny/górny)";String action=op==Op.BASE?"Początek":op==Op.UNION?"Dodaj":op==Op.DIFFERENCE?"Wytnij":"Część wspólna";return action+" · "+f+" "+n(dimensions[0]*100)+(form==Form.SPHERE?"":" / "+n(dimensions[1]*100)+" / "+n(dimensions[2]*100))+" cm; środek "+n(center[0]*100)+" / "+n(center[1]*100)+" / "+n(center[2]*100)+" cm"+(axis==2?"":". Oś "+(op==Op.BASE?"walca bazowego ":"wycięcia ")+(axis==0?"X":"Y"));}
 }
 static final class Check {
  private final double[] origin;final boolean clear;final double distance;final int axis;
  Check(double x,double y,double z,boolean clear,double fromTop)throws IOException{this(x,y,z,clear,fromTop,2);}
  Check(double x,double y,double z,boolean clear,double fromTop,int axis)throws IOException{
   need(axis>=0&&axis<=2,"Oś kontroli.");this.axis=axis;origin=cm(new double[]{x,y,z},-1500,1500);this.clear=clear;distance=clear?0:finite(fromTop,.05,3000)/100.0;
  }
  GeometryReceiptBridge070.Ray ray()throws Exception{return new GeometryReceiptBridge070.Ray(origin,axis,-1,clear,clear?0:Math.max(.00001,distance-.001),clear?0:distance+.001);}
  String summary(){return (axis==2?"Pionowo w dół od ":"Wzdłuż "+(axis==0?"X":"Y")+" w stronę malejących współrzędnych od ")+n(origin[0]*100)+" / "+n(origin[1]*100)+" / "+n(origin[2]*100)+" cm: "+(clear?"wolny przelot":"pierwsza powierzchnia po "+n(distance*100)+" cm (±1 mm)");}
 }
 private final byte[] source;private final double[] material,lo,hi;final int holes;private final Check[] checks;private final Part[] retainedParts;final String human;final double minVolume,maxVolume;
 GeometryTypedPlan070(List<Part> input,double[] m,double[] loCm,double[] hiCm,int holes,List<Check> checks)throws Exception{
  this(input,m,loCm,hiCm,holes,checks,null);
 }
 GeometryTypedPlan070(List<Part> input,double[] m,double[] loCm,double[] hiCm,int holes,List<Check> checks,double[] objectiveVolume)throws Exception{
  need(input!=null&&input.size()>=1&&input.size()<=6&&m!=null&&m.length==5&&checks!=null&&checks.size()>=1&&checks.size()<=8,"Wybierz bryły, materiał i kontrolę.");
  retainedParts=input.toArray(new Part[0]);this.material=m.clone();for(double v:material)finite(v,0,1);
  lo=cm(loCm,-1500,1500);hi=cm(hiCm,-1500,1500);for(int i=0;i<3;i++)need(lo[i]<hi[i],"Nieprawidłowe granice modelu.");
  need(holes>=0&&holes<=20,"Liczba otworów.");this.holes=holes;this.checks=checks.toArray(new Check[0]);double vmax=1;
  for(int i=0;i<3;i++)vmax*=hi[i]-lo[i];double broadMax=Math.min(1000,vmax+1.e-6);need(broadMax>1.e-10,"Nieprawidłowa objętość.");
  if(objectiveVolume==null){minVolume=1.e-10;maxVolume=broadMax;}else{need(objectiveVolume.length==2,"Objective volume");minVolume=finite(objectiveVolume[0],1.e-10,broadMax);maxVolume=finite(objectiveVolume[1],1.e-10,broadMax);need(minVolume<maxVolume,"Objective volume range");}
  StringBuilder human=new StringBuilder("Bryły i działania — cm, osie X/Y/Z; Z jest wysokością:\n");
  int cost=0,depth=0;String shape=null;Op group=null;List<String> groupShapes=new ArrayList<>();
  for(int i=0;i<input.size();i++){Part p=input.get(i);need(p!=null&&(i==0?p.op==Op.BASE:p.op!=Op.BASE),"Kolejność brył.");cost+=p.cost();need(cost<=16000,"Budżet siatki.");
   human.append(i+1).append(". ").append(p.summary()).append('\n');
   if(i==0){shape=p.shape();continue;}
   if(group!=p.op){if(group!=null){shape=combine(group,groupShapes);depth++;}group=p.op;groupShapes=new ArrayList<>();groupShapes.add(shape);}
   groupShapes.add(p.shape());
  }
  if(group!=null){shape=combine(group,groupShapes);depth++;}need(depth<=5,"Limit złożoności.");
  double[] rgb={material[0],material[1],material[2]};
  String text="{\"material\":{\"baseColor\":"+vec(rgb)+",\"metallic\":"+n(material[3])+",\"roughness\":"+n(material[4])+"},\"schema\":\"bob.csg.1\",\"shape\":"+shape+",\"units\":\"m\"}";
  source=text.getBytes(StandardCharsets.UTF_8);need(source.length<=16384,"Limit recepty.");
  human.append("Kolor RGB ").append(vec(rgb)).append(", metaliczność ").append(n(material[3])).append(", szorstkość ").append(n(material[4])).append("\nOczekiwane granice od ").append(vec(lo)).append(" do ").append(vec(hi)).append(" m; liczba otworów przelotowych ").append(holes).append(".\n");
  for(Check c:this.checks){need(c!=null&&c.origin[c.axis]>=hi[c.axis],c!=null&&c.axis==2?"Punkt kontroli musi być ponad modelem.":"Punkt kontroli musi być poza granicą wybranej osi.");human.append(c.summary()).append('\n');}
  human.append("Sprawdzę zamkniętą, spójną siatkę, materiał, granice i zadane promienie; objętość dodatnią nie większą niż obwiednia. Podgląd geometrii, nie render fotograficzny.");this.human=human.toString();
 }
 static String combine(Op o,List<String> shapes){return "{\"op\":\""+(o==Op.UNION?"union":o==Op.DIFFERENCE?"difference":"intersection")+"\",\"shapes\":["+String.join(",",shapes)+"]}";}
 static double[] toCm(double[] a){double[] v=new double[a.length];for(int i=0;i<a.length;i++)v[i]=BigDecimal.valueOf(a[i]).movePointRight(2).doubleValue();return v;}
 double[] materialPercent(){return toCm(material);}
 GeometryTypedPlan070 withMaterialPercent(double[] values)throws Exception{
  need(values!=null&&values.length==5,"Materiał.");double[] m=new double[5];for(int i=0;i<5;i++)m[i]=BigDecimal.valueOf(finite(values[i],0,100)).movePointLeft(2).doubleValue();
  return new GeometryTypedPlan070(Arrays.asList(retainedParts),m,toCm(lo),toCm(hi),holes,Arrays.asList(checks),new double[]{minVolume,maxVolume});
 }
 String sourceText(){return new String(source,StandardCharsets.UTF_8);}
 byte[] source(){return source.clone();}
 /** Exact existing typed form facts for independently checked multi-part host assembly. */
 String assemblyApproved(){
  StringJoiner ray=new StringJoiner(",","[","]");for(Check r:checks)ray.add("{\"origin\":"+vec(r.origin)+",\"axis\":"+r.axis+",\"direction\":-1,\"hit\":"+(!r.clear)+"}");
  return "{\"geometry\":"+sourceText()+",\"proof\":{\"bounds\":["+vec(lo)+","+vec(hi)+"],\"genus\":"+holes+",\"volume_range\":["+n(minVolume)+","+n(maxVolume)+"],\"rays\":"+ray+"}}";
 }
 GeometryReceiptBridge070 bridge()throws Exception{GeometryReceiptBridge070.Ray[] r=new GeometryReceiptBridge070.Ray[checks.length];for(int i=0;i<r.length;i++)r[i]=checks[i].ray();return new GeometryReceiptBridge070(source,material,lo,hi,holes,minVolume,maxVolume,r);}
}
