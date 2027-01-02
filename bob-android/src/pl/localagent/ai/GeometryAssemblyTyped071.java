package pl.localagent.ai;
import java.util.*;
import org.json.*;
/** Host-only typed assembly compiler. Visual components retain existing typed form and nearest-ray checks. */
final class GeometryAssemblyTyped071{
 static void need(boolean b,String m){GeometryAssemblyHost071.need(b,m);}
 static final class Component{
  final String name;final GeometryTypedPlan070 shape;private final double[] origin,pivot;
  Component(String name,GeometryTypedPlan070 shape,double[] originCm,double[] pivotCm)throws Exception{
   need(name!=null&&name.matches("[a-z][a-z0-9_]{0,23}")&&shape!=null,"component");this.name=name;this.shape=shape;
   origin=GeometryTypedPlan070.cm(originCm,-500,500);pivot=GeometryTypedPlan070.cm(pivotCm,-500,500);
  }
  double[] pivotCm(){return GeometryTypedPlan070.toCm(pivot);}
  double[] materialPercent(){return shape.materialPercent();}
  JSONObject spec()throws Exception{return GeometryAssemblyHost071.obj("id",name,"origin",GeometryAssemblyHost071.arr(origin),"pivot",GeometryAssemblyHost071.arr(pivot),"approved",new JSONObject(shape.assemblyApproved()));}
 }
 static final class Contact{
  final String lower,upper;final int axis;private final double[][] points;
  Contact(String l,String u,double[][] samples)throws Exception{this(l,u,samples,2);}
  Contact(String l,String u,double[][] samples,int axis)throws Exception{
   need(l!=null&&u!=null&&samples!=null&&samples.length>=3&&samples.length<=5&&axis>=0&&axis<=2,"contact");lower=l;upper=u;this.axis=axis;points=new double[samples.length][];
   for(int i=0;i<samples.length;i++)points[i]=GeometryTypedPlan070.cm(samples[i],-500,500);
  }
  JSONObject spec()throws Exception{JSONArray a=new JSONArray();for(double[] q:points)a.put(GeometryAssemblyHost071.arr(q));JSONObject j=GeometryAssemblyHost071.obj("lower",lower,"upper",upper,"samples",a);if(axis!=2)j.put("axis",axis);return j;}
 }
 private final List<Component> components;private final List<Contact> contacts;private final byte[] plan;final String human;
 GeometryAssemblyTyped071(List<Component> parts,List<Contact> contacts)throws Exception{
  need(parts!=null&&parts.size()>=2&&parts.size()<=6&&contacts!=null&&contacts.size()>=1&&contacts.size()<=15,"assembly");
  components=new ArrayList<>(parts);this.contacts=new ArrayList<>(contacts);Set<String> names=new HashSet<>();JSONArray a=new JSONArray(),b=new JSONArray();StringBuilder text=new StringBuilder("Osobne edytowalne części — cm; położenie i punkt obrotu.\n");
  for(Component c:components){need(c!=null&&names.add(c.name),"duplicate component");a.put(c.spec());text.append(c.name).append(" — położenie (m) ").append(Arrays.toString(c.origin)).append(" punkt obrotu (m) ").append(Arrays.toString(c.pivot)).append("\n").append(c.shape.human).append("\n");}
  Set<String> edges=new HashSet<>();Map<String,Set<String>> adj=new HashMap<>();for(String n:names)adj.put(n,new HashSet<>());
  for(Contact c:contacts){need(c!=null&&names.contains(c.lower)&&names.contains(c.upper)&&!c.lower.equals(c.upper)&&!edges.contains(c.upper+":"+c.lower)&&edges.add(c.lower+":"+c.upper),"contact IDs");
   int a0=c.axis==0?1:0,a1=c.axis==2?1:2;double area=0;for(int i=0;i<c.points.length;i++){need(Math.abs(c.points[i][c.axis]-c.points[0][c.axis])<1e-5,"contact plane");for(int j=0;j<i;j++)for(int k=0;k<j;k++)area=Math.max(area,Math.abs((c.points[j][a0]-c.points[i][a0])*(c.points[k][a1]-c.points[i][a1])-(c.points[j][a1]-c.points[i][a1])*(c.points[k][a0]-c.points[i][a0])));}
   need(area>1e-6,"contact area");adj.get(c.lower).add(c.upper);adj.get(c.upper).add(c.lower);b.put(c.spec());text.append(c.axis==2?"Styk ":"Styk boczny ("+(c.axis==0?"X":"Y")+") ").append(c.lower).append(" → ").append(c.upper).append(" ").append(Arrays.deepToString(c.points)).append(" m\n");
  }
  Set<String> seen=new HashSet<>();ArrayDeque<String> pending=new ArrayDeque<>();pending.add(components.get(0).name);while(!pending.isEmpty()){String n=pending.pop();if(seen.add(n))pending.addAll(adj.get(n));}need(seen.equals(names),"disconnected contact graph");
  plan=GeometryAssemblyHost071.utf(GeometryAssemblyHost071.canonical(GeometryAssemblyHost071.obj("schema","bob.csg.assembly.proof.1","parts",a,"contacts",b)));
  need(plan.length<=65536,"plan bytes");human=text.append("Sprawdzam rzeczywiste zamknięte siatki, wskazane styki i brak nakładania obwiedni. To geometria, nie wytrzymałość. Bez internetu i zapisu w projekcie.").toString();
 }
 List<Component> parts(){return new ArrayList<>(components);}
 GeometryAssemblyTyped071 revise(String name,double[] materialPercent,double[] pivotCm)throws Exception{
  need(name!=null&&(materialPercent!=null||pivotCm!=null),"revision");List<Component> result=new ArrayList<>();boolean found=false;
  for(Component c:components){if(c.name.equals(name)){found=true;result.add(new Component(c.name,materialPercent==null?c.shape:c.shape.withMaterialPercent(materialPercent),GeometryTypedPlan070.toCm(c.origin),pivotCm==null?c.pivotCm():pivotCm));}else result.add(c);}
  need(found,"unknown component");GeometryAssemblyTyped071 next=new GeometryAssemblyTyped071(result,contacts);need(!Arrays.equals(plan,next.plan),"no change");return next;
 }
 byte[] plan(){return plan.clone();}
 Map<String,byte[]> sources()throws Exception{
  Map<String,byte[]> result=new LinkedHashMap<>();
  for(Component c:components){byte[] src=GeometryAssemblyHost071.utf(GeometryAssemblyHost071.canonical(new JSONObject(c.shape.sourceText())));
   // Existing bridge source digest must exactly match the normalized form source.
   need(Arrays.equals(src,c.shape.source()),"canonical typed source mismatch");result.put(c.name,src);}
  return result;
 }
 byte[] finish(String reviewedHash,Map<String,byte[]> receipts)throws Exception{
  need(reviewedHash!=null&&reviewedHash.equals(GeometryAssemblyHost071.hash(plan)),"reviewed plan digest");need(receipts!=null&&receipts.size()==components.size(),"receipt count");
  Map<String,byte[]> snapshot=new LinkedHashMap<>();
  for(Component c:components){byte[] raw=receipts.get(c.name);need(raw!=null&&raw.length>=128&&raw.length<=480128,"receipt bounds");snapshot.put(c.name,raw.clone());}
  need(snapshot.keySet().equals(receipts.keySet()),"foreign receipt");
  sources();
  for(Component c:components){GeometryReceiptBridge070 bridge=c.shape.bridge();byte[] raw=snapshot.get(c.name);need(bridge.verify(raw),"nearest receipt");bridge.consume(raw);}
  return GeometryAssemblyHost071.build(plan,reviewedHash,snapshot);
 }
}
