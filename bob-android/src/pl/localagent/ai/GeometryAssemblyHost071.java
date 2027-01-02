package pl.localagent.ai;
import java.nio.*;
import java.nio.charset.StandardCharsets;
import java.util.*;
import org.json.*;
/** Isolated synchronous host proof, not a UI, planner or execution authority. */
final class GeometryAssemblyHost071{
 static final double EPS=1e-5;
 static void need(boolean b,String m){GeometryHost070.need(b,m);}
 static String hash(byte[] b)throws Exception{return GeometryHost070.hex(GeometryHost070.hash(b));}
 static byte[] utf(String s){return s.getBytes(StandardCharsets.UTF_8);}
 static String canonical(Object v)throws Exception{
  if(v instanceof JSONObject){JSONObject j=(JSONObject)v;TreeSet<String> keys=new TreeSet<>();Iterator<String> it=j.keys();while(it.hasNext())keys.add(it.next());StringJoiner out=new StringJoiner(",","{","}");for(String k:keys)out.add(JSONObject.quote(k)+":"+canonical(j.get(k)));return out.toString();}
  if(v instanceof JSONArray){JSONArray a=(JSONArray)v;StringJoiner out=new StringJoiner(",","[","]");for(int i=0;i<a.length();i++)out.add(canonical(a.get(i)));return out.toString();}
  if(v instanceof String)return JSONObject.quote((String)v);
  if(v instanceof Boolean)return v.toString();
  if(v instanceof Number)return JSONObject.numberToString((Number)v);
  throw new IllegalArgumentException("noncanonical value");
 }
 static JSONObject exact(byte[] bytes,int limit)throws Exception{
  need(bytes!=null&&bytes.length>0&&bytes.length<=limit,"JSON size");
  // Limit structural nesting before letting the JSON library parse untrusted bytes.
  int depth=0;boolean quoted=false,escape=false;
  for(byte q:bytes){int a=q&255;if(quoted){if(escape)escape=false;else if(a==92)escape=true;else if(a==34)quoted=false;}else if(a==34)quoted=true;else if(a==123||a==91){need(++depth<=32,"JSON depth");}else if(a==125||a==93){need(--depth>=0,"JSON depth");}}
  need(!quoted&&depth==0,"JSON balance");JSONObject j=new JSONObject(new String(bytes,StandardCharsets.UTF_8));
  need(Arrays.equals(bytes,utf(canonical(j))),"noncanonical/duplicate JSON");
  return j;
 }
 static void fields(JSONObject j,String keys){Set<String> actual=new HashSet<>();Iterator<String> it=j.keys();while(it.hasNext())actual.add(it.next());need(actual.equals(new HashSet<>(Arrays.asList(keys.split(" ")))),"fields");}
 static String str(JSONObject j,String k)throws Exception{Object a=j.get(k);need(a instanceof String,"string");return (String)a;}
 static double num(Object x,double lo,double hi){need(x instanceof Number,"number");double d=((Number)x).doubleValue();need(Double.isFinite(d)&&d>=lo&&d<=hi,"number bounds");return d;}
 static int integer(Object x,int lo,int hi){double d=num(x,lo,hi);need(d==Math.rint(d),"integer");return (int)d;}
 static double[] vec(JSONArray j,double lo,double hi)throws Exception{need(j.length()==3,"vector");double[] a=new double[3];for(int i=0;i<3;i++)a[i]=num(j.get(i),lo,hi);return a;}
 static JSONArray array(JSONObject j,String k,int lo,int hi)throws Exception{JSONArray a=j.getJSONArray(k);need(a.length()>=lo&&a.length()<=hi,"array bounds");return a;}
 static int shape(JSONObject s,int depth,int[] budget)throws Exception{
  need(depth<=7&&++budget[0]<=40,"tree");String op=str(s,"op");int n;
  switch(op){
  case "box":fields(s,"op size");vec(s.getJSONArray("size"),.005,5);budget[1]+=12;break;
  case "sphere":fields(s,"op radius segments");num(s.get("radius"),.005,2.5);n=integer(s.get("segments"),12,48);need(n%4==0,"segments");budget[1]+=2*n*n;break;
  case "cylinder":fields(s,"op height radiusLow radiusHigh segments");num(s.get("height"),.005,5);num(s.get("radiusLow"),.005,2.5);num(s.get("radiusHigh"),0,2.5);n=integer(s.get("segments"),12,64);need(n%4==0,"segments");budget[1]+=4*n;break;
  case "translate":case "rotate":case "scale":fields(s,"op value shape");vec(s.getJSONArray("value"),op.equals("scale")?.1:op.equals("rotate")?-360:-5,op.equals("rotate")?360:5);shape(s.getJSONObject("shape"),depth+1,budget);break;
  case "union":case "difference":case "intersection":fields(s,"op shapes");JSONArray a=array(s,"shapes",2,8);for(int i=0;i<a.length();i++)shape(a.getJSONObject(i),depth+1,budget);break;
  default:throw new IllegalArgumentException("operation");
  }
  need(budget[1]<=16000,"estimated mesh budget");return budget[1];
 }
 static double[] material(JSONObject g)throws Exception{
  fields(g,"schema units shape material");need(str(g,"schema").equals("bob.csg.1")&&str(g,"units").equals("m"),"geometry schema");
  JSONObject m=g.getJSONObject("material");fields(m,"baseColor metallic roughness");double[] color=vec(m.getJSONArray("baseColor"),0,1);shape(g.getJSONObject("shape"),0,new int[2]);
  return new double[]{color[0],color[1],color[2],num(m.get("metallic"),0,1),num(m.get("roughness"),0,1)};
 }
 static class Part {
  String id;double[] origin,pivot,lo,hi;GeometryHost070.Result mesh;
  Part(JSONObject s,Map<String,byte[]> inputs)throws Exception{
   fields(s,"id origin pivot approved");id=str(s,"id");need(id.matches("[a-z][a-z0-9_]{0,23}"),"part id");
   origin=vec(s.getJSONArray("origin"),-5,5);pivot=vec(s.getJSONArray("pivot"),-5,5);
   JSONObject a=s.getJSONObject("approved");fields(a,"geometry proof");JSONObject g=a.getJSONObject("geometry");double[] m=material(g);byte[] source=utf(canonical(g));need(source.length<=16384,"geometry bytes");
   byte[] receipt=inputs.get(id);need(receipt!=null&&receipt.length>=128&&receipt.length<=480128,"receipt size");mesh=GeometryHost070.verify(source,receipt.clone(),m);
   JSONObject p=a.getJSONObject("proof");fields(p,"bounds genus volume_range rays");JSONArray b=array(p,"bounds",2,2);
   double[] bl=vec(b.getJSONArray(0),-15,15),bh=vec(b.getJSONArray(1),-15,15);
   lo=new double[3];hi=new double[3];
   for(int i=0;i<3;i++){need(bl[i]<bh[i]&&Math.abs(bl[i]-mesh.lo[i])<=EPS&&Math.abs(bh[i]-mesh.hi[i])<=EPS,"bounds");lo[i]=mesh.lo[i]+origin[i];hi[i]=mesh.hi[i]+origin[i];need(lo[i]>=-5&&hi[i]<=5,"world bounds");}
   JSONArray vr=array(p,"volume_range",2,2);double vl=num(vr.get(0),1e-10,1000),vh=num(vr.get(1),1e-10,1000);need(vl<vh&&mesh.vol>=vl&&mesh.vol<=vh&&mesh.genus==integer(p.get("genus"),0,20),"volume/genus");
   JSONArray rays=array(p,"rays",1,8);
   for(int i=0;i<rays.length();i++){JSONObject r=rays.getJSONObject(i);fields(r,"origin axis direction hit");Object hit=r.get("hit");need(hit instanceof Boolean,"ray hit");int sign=integer(r.get("direction"),-1,1);need(sign!=0,"ray direction");
    GeometryReceiptBridge070.Ray ray=new GeometryReceiptBridge070.Ray(vec(r.getJSONArray("origin"),-15,15),integer(r.get("axis"),0,2),sign,!(Boolean)hit,1e-9,30);
    need(Double.isFinite(GeometryReceiptBridge070.nearest(mesh,ray))==(Boolean)hit,"semantic ray");
   }
  }
  double faceZ(double x,double y,boolean top){return face(2,x,y,top);}
  double face(int axis,double x,double y,boolean top){return GeometryAssemblyHost071.face(mesh,origin,axis,x,y,top);}
 }
 static double point(GeometryHost070.Result mesh,double[] origin,int vertex,int axis){return mesh.p[3*vertex+axis]+origin[axis];}
 static double face(GeometryHost070.Result mesh,double[] origin,int axis,double x,double y,boolean top){
   int a0=axis==0?1:0,a1=axis==2?1:2;double best=top?Double.NEGATIVE_INFINITY:Double.POSITIVE_INFINITY;
   for(int i=0;i<mesh.t.length;i+=3){int a=mesh.t[i],b=mesh.t[i+1],d=mesh.t[i+2];double ax=point(mesh,origin,a,a0),ay=point(mesh,origin,a,a1),az=point(mesh,origin,a,axis),bx=point(mesh,origin,b,a0)-ax,by=point(mesh,origin,b,a1)-ay,dx=point(mesh,origin,d,a0)-ax,dy=point(mesh,origin,d,a1)-ay,det=bx*dy-by*dx;
    if(Math.abs(det)<1e-14)continue;double u=((x-ax)*dy-(y-ay)*dx)/det,w=(bx*(y-ay)-by*(x-ax))/det;
    if(u>=-1e-8&&w>=-1e-8&&u+w<=1+1e-8){double z=az+u*(point(mesh,origin,b,axis)-az)+w*(point(mesh,origin,d,axis)-az);best=top?Math.max(best,z):Math.min(best,z);}
   }return best;
 }
 static void verifyContact(GeometryHost070.Result l,double[] lo,GeometryHost070.Result u,double[] uo,int axis,double[][] samples)throws Exception{
  need(l!=null&&u!=null&&l!=u&&lo!=null&&uo!=null&&lo.length==3&&uo.length==3&&axis>=0&&axis<=2&&samples!=null&&samples.length>=3&&samples.length<=5,"contact inputs");
  int a0=axis==0?1:0,a1=axis==2?1:2;double area=0;
  for(double[] q:samples){need(q!=null&&q.length==3,"contact sample");for(double v:q)need(Double.isFinite(v)&&Math.abs(v)<=5,"contact coordinate");}
  for(double[] q:samples){need(Math.abs(q[axis]-samples[0][axis])<EPS&&Math.abs(l.hi[axis]+lo[axis]-q[axis])<=EPS&&Math.abs(u.lo[axis]+uo[axis]-q[axis])<=EPS,"contact plane");need(Math.abs(face(l,lo,axis,q[a0],q[a1],true)-q[axis])<=EPS&&Math.abs(face(u,uo,axis,q[a0],q[a1],false)-q[axis])<=EPS,"contact sample miss");}
  for(int x=0;x<samples.length;x++)for(int y=0;y<x;y++)for(int z=0;z<y;z++)area=Math.max(area,Math.abs((samples[y][a0]-samples[x][a0])*(samples[z][a1]-samples[x][a1])-(samples[y][a1]-samples[x][a1])*(samples[z][a0]-samples[x][a0])));
  need(area>1e-6,"collinear footprint");
 }
 static byte[] build(byte[] plan,String expectedPlanSha,Map<String,byte[]> receipts)throws Exception{
  need(plan!=null&&plan.length>0&&plan.length<=65536,"plan bytes");plan=plan.clone();need(expectedPlanSha!=null&&expectedPlanSha.equals(hash(plan)),"review digest");
  need(receipts!=null&&receipts.size()>=2&&receipts.size()<=6,"receipt set");Map<String,byte[]> snapshot=new HashMap<>();for(Map.Entry<String,byte[]> e:receipts.entrySet()){byte[] raw=e.getValue();need(e.getKey()!=null&&e.getKey().matches("[a-z][a-z0-9_]{0,23}")&&raw!=null&&raw.length>=128&&raw.length<=480128&&snapshot.size()<6,"receipt bounds");snapshot.put(e.getKey(),raw.clone());}receipts=snapshot;
  JSONObject p=exact(plan,65536);fields(p,"schema parts contacts");need(str(p,"schema").equals("bob.csg.assembly.proof.1"),"assembly schema");
  Map<String,Part> parts=new LinkedHashMap<>();JSONArray input=array(p,"parts",2,6);int triangles=0;
  for(int i=0;i<input.length();i++){Part q=new Part(input.getJSONObject(i),receipts);need(parts.put(q.id,q)==null,"duplicate part");triangles+=q.mesh.t.length/3;need(triangles<=20000,"total triangle budget");}
  need(parts.keySet().equals(receipts.keySet()),"foreign receipt");
  List<Part> list=new ArrayList<>(parts.values());
  for(int i=0;i<list.size();i++)for(int k=0;k<i;k++){Part a=list.get(i),b=list.get(k);boolean separate=false;for(int z=0;z<3;z++)separate|=Math.min(a.hi[z],b.hi[z])-Math.max(a.lo[z],b.lo[z])<=EPS;need(separate,"positive AABB overlap");}
  JSONArray contacts=array(p,"contacts",1,15);Map<String,Set<String>> adjacency=new HashMap<>();for(String n:parts.keySet())adjacency.put(n,new HashSet<>());
  for(int i=0;i<contacts.length();i++){JSONObject e=contacts.getJSONObject(i);int axis=2;if(e.has("axis")){fields(e,"lower upper samples axis");axis=integer(e.get("axis"),0,1);}else fields(e,"lower upper samples");String lower=str(e,"lower"),upper=str(e,"upper");Part l=parts.get(lower),u=parts.get(upper);need(l!=null&&u!=null&&l!=u&&adjacency.get(lower).add(upper),"contact reference/duplicate");adjacency.get(upper).add(lower);
   JSONArray a=array(e,"samples",3,5);double[][] samples=new double[a.length()][];
   for(int k=0;k<a.length();k++)samples[k]=vec(a.getJSONArray(k),-5,5);
   verifyContact(l.mesh,l.origin,u.mesh,u.origin,axis,samples);
  }
  Set<String> seen=new HashSet<>();ArrayDeque<String> pending=new ArrayDeque<>();pending.add(list.get(0).id);while(!pending.isEmpty()){String s=pending.pop();if(seen.add(s))pending.addAll(adjacency.get(s));}need(seen.equals(parts.keySet()),"disconnected contacts");
  return glb(list);
 }
 static JSONArray arr(double... a)throws Exception{JSONArray j=new JSONArray();for(double x:a)j.put(x);return j;}
 static JSONArray xyz(double[] a)throws Exception{return arr(a[0],a[2],-a[1]);}
 static JSONObject obj(Object... a)throws Exception{JSONObject j=new JSONObject();for(int i=0;i<a.length;i+=2)j.put((String)a[i],a[i+1]);return j;}
 static byte[] glb(List<Part> parts)throws Exception{
  JSONArray nodes=new JSONArray(),meshes=new JSONArray(),materials=new JSONArray(),indices=new JSONArray(),views=new JSONArray(),accessors=new JSONArray();
  int length=0;for(Part p:parts)length+=4*(p.mesh.p.length+p.mesh.t.length);ByteBuffer bin=ByteBuffer.allocate(length).order(ByteOrder.LITTLE_ENDIAN);
  for(int i=0;i<parts.size();i++){Part p=parts.get(i);GeometryHost070.Result m=p.mesh;int start=bin.position();double[] lo={Double.POSITIVE_INFINITY,Double.POSITIVE_INFINITY,Double.POSITIVE_INFINITY},hi={-lo[0],-lo[1],-lo[2]};
   for(int k=0;k<m.p.length;k+=3){float[] v={(float)(m.p[k]-p.pivot[0]),(float)(m.p[k+2]-p.pivot[2]),(float)(p.pivot[1]-m.p[k+1])};for(int a=0;a<3;a++){bin.putFloat(v[a]);lo[a]=Math.min(lo[a],v[a]);hi[a]=Math.max(hi[a],v[a]);}}
   views.put(obj("buffer",0,"byteOffset",start,"byteLength",bin.position()-start,"target",34962));accessors.put(obj("bufferView",2*i,"componentType",5126,"count",m.p.length/3,"type","VEC3","min",arr(lo),"max",arr(hi)));
   start=bin.position();for(int k:m.t)bin.putInt(k);views.put(obj("buffer",0,"byteOffset",start,"byteLength",bin.position()-start,"target",34963));accessors.put(obj("bufferView",2*i+1,"componentType",5125,"count",m.t.length,"type","SCALAR"));
   materials.put(obj("name",p.id+"_material","pbrMetallicRoughness",obj("baseColorFactor",arr(m.mat[0],m.mat[1],m.mat[2],1),"metallicFactor",m.mat[3],"roughnessFactor",m.mat[4])));
   meshes.put(obj("name",p.id,"primitives",new JSONArray().put(obj("attributes",obj("POSITION",2*i),"indices",2*i+1,"material",i))));double[] position={p.origin[0]+p.pivot[0],p.origin[1]+p.pivot[1],p.origin[2]+p.pivot[2]};
   nodes.put(obj("name",p.id,"mesh",i,"translation",xyz(position)));indices.put(i);
  }
  JSONObject j=obj("asset",obj("version","2.0","generator","Bob assembly JVM proof"),"scene",0,"scenes",new JSONArray().put(obj("nodes",indices)),"nodes",nodes,"meshes",meshes,"materials",materials,"bufferViews",views,"accessors",accessors,"buffers",new JSONArray().put(obj("byteLength",length)));
  byte[] jb=utf(canonical(j));int pad=(jb.length+3)&~3;ByteBuffer out=ByteBuffer.allocate(28+pad+length).order(ByteOrder.LITTLE_ENDIAN);out.putInt(0x46546c67).putInt(2).putInt(out.capacity()).putInt(pad).putInt(0x4e4f534a).put(jb);while(out.position()<20+pad)out.put((byte)32);out.putInt(length).putInt(0x004e4942).put(bin.array());
  need(out.capacity()<=6*1024*1024,"GLB cap");return out.array();
 }
}
