package pl.localagent.ai;
import java.util.*;
import org.json.*;
/** Host-only compound edit proof, no WebView/Android/UI or arbitrary file access. */
final class GeometryCompoundEdit072 {
 static final class Change{
  final Map<String,double[]> materials;final Map<String,GeometryTypedPlan070> replacements;
  final List<GeometryAssemblyTyped071.Component> additions;final List<GeometryAssemblyTyped071.Contact> contacts;
  Change(Map<String,double[]> m,Map<String,GeometryTypedPlan070> r,List<GeometryAssemblyTyped071.Component>a,List<GeometryAssemblyTyped071.Contact>c)throws Exception{
   GeometryReviewState070.need(m!=null&&r!=null&&a!=null&&c!=null&&m.size()<=6&&r.size()<=3&&a.size()<=3&&c.size()<=15);
   materials=new LinkedHashMap<>();for(Map.Entry<String,double[]>e:m.entrySet()){GeometryReviewState070.need(e.getKey()!=null&&e.getValue()!=null&&e.getValue().length==5);materials.put(e.getKey(),e.getValue().clone());}
   replacements=new LinkedHashMap<>(r);additions=new ArrayList<>(a);contacts=new ArrayList<>(c);
  }
 }
 static final class Plan{
  final GeometryAssemblyTyped071 next;final Set<String> changed,replaced;final List<String> appended;
  Plan(GeometryAssemblyTyped071 p,Set<String> m,Set<String> r,List<String>a){next=p;changed=new LinkedHashSet<>(m);replaced=new LinkedHashSet<>(r);appended=new ArrayList<>(a);}
 }
 static void need(boolean b)throws Exception{GeometryReviewState070.need(b);}
 static void verify(byte[] old,byte[] now,GeometryAssemblyTyped071 prior,Plan plan,GeometryAssemblyWork071.Saved before,GeometryAssemblyWork071.Saved after)throws Exception{
  WorldPbr068.Parsed a=WorldPbr068.parse(old),b=WorldPbr068.parse(now);JSONObject x=a.doc,y=b.doc;int n=prior.parts().size();
  need(y.getJSONArray("nodes").length()==n+plan.appended.size()&&WorldPbr068.samePrefix(y.getJSONArray("nodes"),x.getJSONArray("nodes"))&&WorldPbr068.samePrefix(y.getJSONArray("meshes"),x.getJSONArray("meshes")));
  if(plan.replaced.isEmpty()){need(Arrays.equals(a.bin,Arrays.copyOf(b.bin,a.bin.length))&&WorldPbr068.samePrefix(y.getJSONArray("accessors"),x.getJSONArray("accessors"))&&WorldPbr068.samePrefix(y.getJSONArray("bufferViews"),x.getJSONArray("bufferViews")));}
  JSONObject oldPlan=new JSONObject(new String(prior.plan(),java.nio.charset.StandardCharsets.UTF_8)),nextPlan=new JSONObject(new String(plan.next.plan(),java.nio.charset.StandardCharsets.UTF_8));
  need(WorldPbr068.samePrefix(nextPlan.getJSONArray("contacts"),oldPlan.getJSONArray("contacts")));
  List<GeometryAssemblyTyped071.Component> oldParts=prior.parts(),newParts=plan.next.parts();
  for(int i=0;i<n;i++){
   GeometryAssemblyTyped071.Component o=oldParts.get(i),q=newParts.get(i);String name=o.name;need(name.equals(q.name)&&Arrays.equals(o.originCm(),q.originCm())&&Arrays.equals(o.pivotCm(),q.pivotCm()));
   JSONObject om=x.getJSONArray("materials").getJSONObject(i),nm=y.getJSONArray("materials").getJSONObject(i);boolean changed=plan.changed.contains(name),replaced=plan.replaced.contains(name);
   if(!changed&&!replaced){need(om.toString().equals(nm.toString())&&before.sameReceipt(name,after));}
   else{double[] mat=GeometryAssemblyHost071.material(new JSONObject(q.shape.sourceText()));JSONObject expected=GeometryAssemblyHost071.obj("name",name+"_material","pbrMetallicRoughness",GeometryAssemblyHost071.obj("baseColorFactor",GeometryAssemblyHost071.arr(mat[0],mat[1],mat[2],1),"metallicFactor",mat[3],"roughnessFactor",mat[4]));need(GeometryAssemblyHost071.canonical(expected).equals(GeometryAssemblyHost071.canonical(nm)));}
   JSONObject ap=x.getJSONArray("meshes").getJSONObject(i).getJSONArray("primitives").getJSONObject(0),bp=y.getJSONArray("meshes").getJSONObject(i).getJSONArray("primitives").getJSONObject(0);
   double[][] v=WorldPbr068.vecs(x,a.bin,ap.getJSONObject("attributes").get("POSITION"),3),w=WorldPbr068.vecs(y,b.bin,bp.getJSONObject("attributes").get("POSITION"),3);
   int[] vi=WorldPbr068.refs(x,a.bin,ap,v.length),wi=WorldPbr068.refs(y,b.bin,bp,w.length);
   boolean identical=Arrays.deepEquals(v,w)&&Arrays.equals(vi,wi);
   need(replaced?!identical:identical);
  }
 }
}
