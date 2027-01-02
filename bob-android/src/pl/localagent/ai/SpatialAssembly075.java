package pl.localagent.ai;
import java.util.*;
import java.nio.charset.StandardCharsets;
/** Host-only bounded spatial description compiler. No raw model JSON, UI, project writer or authority. */
final class SpatialAssembly075 {
 static void need(boolean b)throws Exception{GeometryTypedPlan070.need(b,"Niepotwierdzony opis przestrzenny.");}
 static boolean finite(double x,double lo,double hi){return Double.isFinite(x)&&x>=lo&&x<=hi;}
 static double[] vec(double[] a,int n,double lo,double hi)throws Exception{need(a!=null&&a.length==n);double[] v=a.clone();for(double q:v)need(finite(q,lo,hi));return v;}
 static boolean id(String s){return s!=null&&s.matches("[a-z][a-z0-9_]{0,23}");}
 enum Shape{BOX,CIRCLE}
 static final class Hole{final Shape shape;private final double[] size,xy;Hole(Shape f,double[] s,double[] p)throws Exception{need(f!=null);shape=f;size=vec(s,2,.5,490);xy=vec(p,2,-500,500);need(f==Shape.BOX||size[0]==size[1]);}}
 static final class Part{final String id;final Shape shape;private final double[] d,c,p,m;private final List<Hole> holes;
  Part(String id,Shape shape,double[] d,double[] c,double[] p,double[] m,List<Hole> holes)throws Exception{need(id(id)&&shape!=null&&holes!=null&&holes.size()<=5);this.id=id;this.shape=shape;this.d=vec(d,3,.5,500);this.c=vec(c,3,-500,500);this.p=vec(p,3,-500,500);this.m=vec(m,5,0,100);this.holes=Collections.unmodifiableList(new ArrayList<>(holes));need(shape==Shape.BOX||this.d[0]==this.d[1]);double[][] b=bounds();for(double[] q:b)vec(q,3,-500,500);
   for(int i=0;i<holes.size();i++){Hole h=this.holes.get(i);need(h!=null);double x=Math.abs(h.xy[0])+h.size[0]/2,y=Math.abs(h.xy[1])+h.size[1]/2;need(shape==Shape.BOX?x<this.d[0]/2-.1&&y<this.d[1]/2-.1:Math.hypot(x,y)<this.d[0]/2*Math.cos(Math.PI/64)-.1);
    for(int k=0;k<i;k++){Hole old=this.holes.get(k);need(Math.abs(h.xy[0]-old.xy[0])>(h.size[0]+old.size[0])/2+.1||Math.abs(h.xy[1]-old.xy[1])>(h.size[1]+old.size[1])/2+.1);}}
  }
  double[][] bounds(){double[][] b=new double[2][3];for(int i=0;i<3;i++){b[0][i]=c[i]-d[i]/2;b[1][i]=c[i]+d[i]/2;}return b;}
  boolean solid(double x,double y){x-=c[0];y-=c[1];double w=d[0]/2,z=d[1]/2;boolean ok=shape==Shape.BOX?Math.abs(x)<w-.05&&Math.abs(y)<z-.05:Math.hypot(x,y)<w*Math.cos(Math.PI/64)-.05;for(Hole h:holes){double dx=x-h.xy[0],dy=y-h.xy[1];ok&=h.shape==Shape.CIRCLE?Math.hypot(dx,dy)>h.size[0]/2+.05:Math.abs(dx)>h.size[0]/2+.05||Math.abs(dy)>h.size[1]/2+.05;}return ok;}
  double volume(){double v=area(shape,d[0],d[1]);for(Hole h:holes)v-=area(h.shape,h.size[0],h.size[1]);return v*d[2]/1e6;}
 }
 static final class Contact{final String lower,upper;final int axis;Contact(String a,String b)throws Exception{this(a,b,2);}Contact(String a,String b,int z)throws Exception{need(id(a)&&id(b)&&!a.equals(b)&&z>=0&&z<=2);lower=a;upper=b;axis=z;}}
 static int[] tangents(int axis){return new int[]{axis==0?1:0,axis==2?1:2};}
 static double[] point(double[] q,int axis,double coord){int[] uv=tangents(axis);double[] w=new double[3];w[axis]=coord;w[uv[0]]=q[0];w[uv[1]]=q[1];return w;}
 static boolean faceInside(Part p,double[] q,int axis){if(axis==2)return p.solid(q[0],q[1]);double[][] b=p.bounds();if(p.shape!=Shape.BOX)return false;for(int i:tangents(axis))if(!(b[0][i]+.05<q[i]&&q[i]<b[1][i]-.05))return false;return true;}
 static double area(Shape s,double w,double d){return s==Shape.BOX?w*d:32*Math.sin(Math.PI*2/64)*Math.pow(w/2,2);}
 static List<double[]> grid(double[] lo,double[] hi){List<double[]> q=new ArrayList<>();for(double i:new double[]{.2,.35,.5,.65,.8})for(double j:new double[]{.2,.35,.5,.65,.8})q.add(new double[]{lo[0]+i*(hi[0]-lo[0]),lo[1]+j*(hi[1]-lo[1])});return q;}
 static double triangle(double[] a,double[] b,double[] c){return Math.abs((b[0]-a[0])*(c[1]-a[1])-(b[1]-a[1])*(c[0]-a[0]));}
 static final class Proposal{private final String goalSha,scope;private final GeometryAssemblyTyped071 plan;private final String digest;private Proposal(String goal,String scope,GeometryAssemblyTyped071 p)throws Exception{goalSha=GeometryAssemblyHost071.hash(goal.getBytes(StandardCharsets.UTF_8));this.scope=scope;plan=p;digest=GeometryAssemblyHost071.hash(p.plan());}
  GeometryAssemblyTyped071 reviewed(String original,String owner,boolean explicit)throws Exception{need(explicit&&scope.equals(owner)&&goalSha.equals(GeometryAssemblyHost071.hash(original.getBytes(StandardCharsets.UTF_8)))&&digest.equals(GeometryAssemblyHost071.hash(plan.plan())));return plan;}
 }
 static double[][] witnesses(Part a,Part b,int axis)throws Exception{need(a!=null&&b!=null&&axis>=0&&axis<=2);double[][] l=a.bounds(),u=b.bounds();int[] uv=tangents(axis);need(axis==2||a.shape==Shape.BOX&&b.shape==Shape.BOX);double coord=l[1][axis];need(Math.abs(coord-u[0][axis])<1e-8);double[] lo={Math.max(l[0][uv[0]],u[0][uv[0]]),Math.max(l[0][uv[1]],u[0][uv[1]])},hi={Math.min(l[1][uv[0]],u[1][uv[0]]),Math.min(l[1][uv[1]],u[1][uv[1]])};need(lo[0]<hi[0]&&lo[1]<hi[1]);List<double[]> pool=new ArrayList<>();for(double[] q:grid(lo,hi)){double[] w=point(q,axis,coord);if(faceInside(a,w,axis)&&faceInside(b,w,axis))pool.add(q);}double best=-1;double[][] sample=null;for(int i=0;i<pool.size();i++)for(int j=i+1;j<pool.size();j++)for(int k=j+1;k<pool.size();k++){double[] x=pool.get(i),y=pool.get(j),z=pool.get(k);double ar=triangle(x,y,z);if(ar>best){best=ar;sample=new double[][]{point(x,axis,coord),point(y,axis,coord),point(z,axis,coord)};}}need(sample!=null&&best>.01);return sample;}
 static Proposal prepare(String text,String scope,List<Part> input,List<Contact> pairs,boolean explicit)throws Exception{need(explicit&&text!=null&&text.length()>=1&&text.length()<=2000&&scope!=null&&scope.matches("[0-9a-f]{64}")&&input!=null&&2<=input.size()&&input.size()<=6&&pairs!=null&&1<=pairs.size()&&pairs.size()<=15);
  List<Part> parts=new ArrayList<>(input);List<Contact> edges=new ArrayList<>(pairs);Map<String,Part> index=new LinkedHashMap<>();for(Part p:parts)need(p!=null&&index.put(p.id,p)==null);
  for(int i=0;i<parts.size();i++)for(int j=0;j<i;j++){double[][] a=parts.get(i).bounds(),b=parts.get(j).bounds();boolean separate=false;for(int z=0;z<3;z++)separate|=Math.min(a[1][z],b[1][z])-Math.max(a[0][z],b[0][z])<=1e-8;need(separate);}
  List<GeometryAssemblyTyped071.Component> components=new ArrayList<>();
  for(Part r:parts){double w=r.d[0],d=r.d[1],h=r.d[2];double[][] b=r.bounds();List<GeometryTypedPlan070.Part> shapes=new ArrayList<>();shapes.add(shape(r.shape,GeometryTypedPlan070.Op.BASE,w,d,h,0,0));for(Hole q:r.holes){need(h+2<=500);shapes.add(shape(q.shape,GeometryTypedPlan070.Op.DIFFERENCE,q.size[0],q.size[1],h+2,q.xy[0],q.xy[1]));}
   double[] xy=null;for(double[] q:grid(b[0],b[1]))if(r.solid(q[0],q[1])){xy=q;break;}need(xy!=null&&b[1][2]+1<=500);List<GeometryTypedPlan070.Check> checks=new ArrayList<>();checks.add(new GeometryTypedPlan070.Check(xy[0]-r.c[0],xy[1]-r.c[1],h/2+1,false,1));for(Hole q:r.holes)checks.add(new GeometryTypedPlan070.Check(q.xy[0],q.xy[1],h/2+1,true,0));double[] material=r.m.clone();for(int i=0;i<5;i++)material[i]/=100;double vol=r.volume();need(vol>1e-10);
   GeometryTypedPlan070 plan=new GeometryTypedPlan070(shapes,material,new double[]{-w/2,-d/2,-h/2},new double[]{w/2,d/2,h/2},r.holes.size(),checks,new double[]{vol*(1-1e-5),vol*(1+1e-5)});components.add(new GeometryAssemblyTyped071.Component(r.id,plan,r.c,r.p));}
  List<GeometryAssemblyTyped071.Contact> contacts=new ArrayList<>();for(Contact edge:edges){need(edge!=null&&index.containsKey(edge.lower)&&index.containsKey(edge.upper));Part a=index.get(edge.lower),b=index.get(edge.upper);int axis=edge.axis;double[][] sample=witnesses(a,b,axis);contacts.add(new GeometryAssemblyTyped071.Contact(edge.lower,edge.upper,sample,axis));}
  return new Proposal(text,scope,new GeometryAssemblyTyped071(components,contacts));
 }
 static GeometryTypedPlan070.Part shape(Shape s,GeometryTypedPlan070.Op op,double w,double d,double h,double x,double y)throws Exception{return new GeometryTypedPlan070.Part(s==Shape.BOX?GeometryTypedPlan070.Form.BOX:GeometryTypedPlan070.Form.CYLINDER,op,s==Shape.BOX?new double[]{w,d,h}:new double[]{h,w/2,w/2},new double[]{x,y,0});}
}
