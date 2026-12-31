package pl.localagent.ai;
import java.util.*;
import static pl.localagent.ai.Portable070.*;
/** HOLD host-owned view model, no model/route authority. Drop on project navigation. */
final class ExperienceUi070 {
 final boolean enabled; final ExperienceBank070 bank;
 private String scope,raw;private List<Map<String,Object>> cards;
 private ExperienceBank070.Bound pending;private String checkpoint,shape;
 private ExperienceBank070.TeachApproval approval;
 ExperienceUi070(ExperienceBank070 b,boolean enabled){this.enabled=enabled;this.bank=enabled?b:null;}
 private String project()throws Exception{String p=bank.scope.project();if(!sha(p))throw new IllegalArgumentException("scope");return p;}
 private void clearView(){scope=null;raw=null;cards=null;}
 private void clearOffer(){pending=null;checkpoint=null;shape=null;approval=null;}
 Map<String,Object> list(){
  clearView();clearOffer();
  if(!enabled)return map("state","disabled","rows",new ArrayList<>());
  try{
   String p=project(),before=bank.db.load();long now=bank.clock.getAsLong();
   List<Map<String,Object>> rows=new ArrayList<>();
   for(Object x:arr(bank.load(before,true).get("rows"))){Map<String,Object>r=obj(x);if(!p.equals(r.get("project")))continue;
    String status=Boolean.TRUE.equals(r.get("revoked"))?"revoked":now<n(r,"created")?"clock":now>=n(r,"expires")?"expired":"active";
    rows.add(map("id",r.get("id"),"created",r.get("created"),"expires",r.get("expires"),"status",status));}
   if(!p.equals(project())||!Objects.equals(before,bank.db.load()))throw new IllegalStateException("changed");
   scope=p;raw=before;cards=rows;
   return copy(map("state","ready","rows",rows));
  }catch(Exception e){return map("state","unavailable","rows",new ArrayList<>());}
 }
 boolean manage(String id,String action,boolean confirmed){
  String p=scope,before=raw;List<Map<String,Object>> snapshot=cards;clearView();clearOffer();
  if(!enabled||!confirmed||snapshot==null||!one(action,"revoke","delete"))return false;
  try{
   if(!p.equals(project())||!Objects.equals(before,bank.db.load())||snapshot.stream().noneMatch(r->id.equals(r.get("id"))))return false;
   Map<String,Object> m=bank.load(before,false);List<Object> rows=arr(m.get("rows"));Map<String,Object> hit=null;
   for(Object x:rows){Map<String,Object> r=obj(x);if(id.equals(r.get("id"))&&p.equals(r.get("project"))){if(hit!=null)return false;hit=r;}}
   if(hit==null)return false;
   if("revoke".equals(action)){if(Boolean.TRUE.equals(hit.get("revoked")))return false;hit.put("revoked",true);}else rows.remove(hit);
   return p.equals(project())&&bank.db.cas(before,bank.auth.seal(m));
  }catch(Exception e){return false;}
 }
 Map<String,Object> offer(ExperienceBank070.Bound b,String cp){
  clearOffer();clearView();if(!enabled)return null;
  try{
   if(!bank.bound(b))return null;
   bank.load(bank.db.load(),true);
   Map<String,Object> row=Runner070.read(cp,b.plan,b.registry,bank.checkpointAuth);
   if(!"done".equals(row.get("phase")))return null;
   for(Object x:arr(row.get("steps")))if(!"verified".equals(obj(x).get("status")))return null;
   if(!Objects.equals(cp,b.checkpoint.load()))return null;
   String s=ExperienceBank070.role(b);int reads=0,checks=0;
   for(Object x:Runner070.steps(b.plan)){if("inspect_receipt".equals(obj(x).get("tool")))checks++;else reads++;}
   pending=b;checkpoint=cp;shape=s;approval=new ExperienceBank070.TeachApproval(b.project(),b.execution(),ExperienceBank070.rawSha(cp));
   return map("state","confirm","reads",reads,"checks",checks,"retention_days",30);
  }catch(Exception e){return null;}
 }
 String learn(boolean confirmed){
  ExperienceBank070.Bound b=pending;String cp=checkpoint,s=shape;ExperienceBank070.TeachApproval a=approval;clearOffer();
  if(!enabled||!confirmed||b==null)return null;
  try{if(!project().equals(a.project)||!ExperienceBank070.role(b).equals(s))return null;return bank.teach(b,cp,a);}catch(Exception e){return null;}
 }
}
