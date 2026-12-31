package pl.localagent.ai;
import java.nio.file.*;
import java.util.*;
final class TestGeometryReceiptBridge070 {
 static GeometryReceiptBridge070.Ray ray(double x,boolean clear,double lo,double hi)throws Exception{return new GeometryReceiptBridge070.Ray(new double[]{x,0,.4},2,-1,clear,lo,hi);}
 static GeometryReceiptBridge070 bridge(String n,byte[] source,boolean wrong)throws Exception{
  boolean after=n.endsWith("after");double[] material={.37,.52,.63,.12,n.equals("joined-after")?.4:.7};
  double[] lo,hi;int genus;double vmin,vmax;GeometryReceiptBridge070.Ray[] rays;
  if(n.startsWith("ring")){lo=new double[]{-.2,-.2,-.06};hi=new double[]{.2,.2,.06};genus=2;vmin=.013;vmax=.015;rays=new GeometryReceiptBridge070.Ray[]{ray(-.08,true,0,0),ray(.08,true,0,0),ray(.12,after,.33,.35)};}
  else if(n.startsWith("cup")){lo=new double[]{-.18,-.18,-.15};hi=new double[]{.18,.18,.15};genus=0;vmin=.01;vmax=.017;double d=after?.5:.515;rays=new GeometryReceiptBridge070.Ray[]{ray(0,false,d-.0001,d+.0001)};}
  else{lo=new double[]{-.15,-.15,-.15};hi=new double[]{after?.24:.30,.15,.15};genus=0;vmin=.015;vmax=.024;rays=new GeometryReceiptBridge070.Ray[]{ray(.28,after,.30,.39),ray(0,false,.2499,.2501)};}
  if(wrong)rays=new GeometryReceiptBridge070.Ray[]{ray(0,true,0,0),ray(0,false,.1,.11)};
  return new GeometryReceiptBridge070(source,material,lo,hi,genus,vmin,vmax,rays);
 }
 public static void main(String[] args)throws Exception{
  Path p=Paths.get(args[0]);
  for(String name:new String[]{"ring-before","ring-after","cup-before","cup-after","joined-before","joined-after"}){
   byte[] source=Files.readAllBytes(p.resolve(name+".json")),receipt=Files.readAllBytes(p.resolve(name+".bin"));
   GeometryReceiptBridge070 b=bridge(name,source,false);if(!b.verify(receipt))throw new AssertionError();
   byte[] glb=b.consume(receipt);if(!Arrays.equals(glb,Files.readAllBytes(p.resolve(name+".jvm.glb"))))throw new AssertionError("GLB parity");
   try{b.consume(receipt);throw new AssertionError("replay accepted");}catch(java.io.IOException expected){}
   GeometryReceiptBridge070 bad=bridge(name,source,true);try{bad.verify(receipt);throw new AssertionError("wrong semantic check accepted");}catch(java.io.IOException expected){}
   b.verify(receipt);byte[] tamper=receipt.clone();tamper[8]^=1;try{b.consume(tamper);throw new AssertionError("tamper");}catch(java.io.IOException expected){}
   b.verify(receipt);b.cancel();try{b.consume(receipt);throw new AssertionError("cancel");}catch(java.io.IOException expected){}
   System.out.println("JVM SEMANTIC_BRIDGE PASS "+name+" GLB exact; wrong ray/tamper/cancel/replay held");
  }
 }
}
