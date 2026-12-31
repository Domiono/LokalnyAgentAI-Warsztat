package pl.localagent.ai;
import java.io.*;import java.util.*;import java.util.function.LongSupplier;
import static pl.localagent.ai.Portable070.*;
/** HOLD host-owned challenge/ingress state. No model permission, no writer. */
final class Challenge070{
 static final String VERSION="bob-cancel-challenge/1",LIVE_DOMAIN="BobAI/live-goal070/1\u0000",CH_DOMAIN="BobAI/cancel-challenge070/1\u0000";
 static final String CANCEL="Anuluj zapis i pokaż różnice",KEEP="Nie zmieniaj zadania";
 interface Pair{String live()throws Exception;String challenge()throws Exception;void live(String raw)throws Exception;void challenge(String raw)throws Exception;}
 interface Work<T>{T run(Pair pair)throws Exception;}
 interface AtomicHost{<T>T transaction(Work<T> work)throws Exception;}
 interface CurrentReceipt{boolean unchanged(Map<String,Object> receipt)throws Exception;}
 final AtomicHost store;final Auth liveAuth,chAuth;final CurrentReceipt current;final LongSupplier now;
 Challenge070(AtomicHost store,Auth liveAuth,Auth chAuth,CurrentReceipt current,LongSupplier now){this.store=store;this.liveAuth=liveAuth;this.chAuth=chAuth;this.current=current;this.now=now;}
 static String uuid(){return UUID.randomUUID().toString().replace("-","");}
 static boolean id(Object x){return x instanceof String&&((String)x).matches("[A-Za-z0-9_-]{1,48}");}
 static String textSha(String text)throws Exception{return digestBytes(utf8(text));}
 static Map<String,Object> ticket(Map<String,Object>row){return map("incarnation",row.get("incarnation"),"generation",row.get("generation"),"project",row.get("project"),"goal_sha",row.get("goal_sha"),"plan_sha",row.get("plan_sha"));}
 static String planSha(Map<String,Object> row)throws Exception{return digest(map("goal_sha",row.get("goal_sha"),"project",row.get("project"),"mode",row.get("mode"),"paths",obj(row.get("receipt")).get("paths")));}
 static boolean validLive(Map<String,Object> row)throws Exception{
  if(!keys(row,"incarnation","generation","project","goal_sha","plan_sha","mode","receipt","pending","revoked")||!s(row,"incarnation").matches("[a-f0-9]{32}")||n(row,"generation")<1||!sha(row.get("project"))||!sha(row.get("goal_sha"))||!one(row.get("mode"),"export_proposal","chat_only","needs_fresh"))return false;
  Map<String,Object>r=obj(row.get("receipt"));if(!keys(r,"paths","source_sha","report","report_sha")||arr(r.get("paths")).size()!=2||new HashSet<>(arr(r.get("paths"))).size()!=2||arr(r.get("source_sha")).size()!=2||!textSha(s(r,"report")).equals(r.get("report_sha"))||!s(r,"report").startsWith("Różnice tekstowe:")||!planSha(row).equals(row.get("plan_sha")))return false;
  for(Object h:arr(r.get("source_sha")))if(!sha(h))return false;
  if("export_proposal".equals(row.get("mode"))){Map<String,Object>p=obj(row.get("pending"));return keys(p,"id","status","output","preview_sha")&&s(p,"id").matches("[a-f0-9]{32}")&&one(p.get("status"),"waiting","proposal_ready")&&s(p,"output").matches("[A-Za-z0-9_-]+\\.txt")&&Objects.equals(p.get("preview_sha"),"waiting".equals(p.get("status"))?null:r.get("report_sha"))&&row.get("revoked")==null;}
  Map<String,Object>rev=obj(row.get("revoked"));return row.get("pending")==null&&keys(rev,"incarnation","proposal_id")&&s(rev,"incarnation").matches("[a-f0-9]{32}")&&s(rev,"proposal_id").matches("[a-f0-9]{32}");
 }
 static boolean validChallenge(Map<String,Object>r){return keys(r,"version","epoch","id","ticket","receipt_sha","pending_id","ingress_id","ingress_sha","status","expires","question")&&VERSION.equals(r.get("version"))&&n(r,"epoch")>=1&&id(r.get("id"))&&id(r.get("pending_id"))&&id(r.get("ingress_id"))&&sha(r.get("receipt_sha"))&&sha(r.get("ingress_sha"))&&keys(obj(r.get("ticket")),"incarnation","generation","project","goal_sha","plan_sha")&&one(r.get("status"),"awaiting_advice","open","consumed","invalidated")&&one(r.get("question"),"cancel","uncertain")&&n(r,"expires")>=0;}
 Map<String,Object> live(Pair p)throws Exception{String raw=p.live();if(raw==null)return null;Map<String,Object>x=liveAuth.open(raw);if(!validLive(x))throw new IOException("live state");return x;}
 Map<String,Object> ch(Pair p)throws Exception{String raw=p.challenge();if(raw==null)return null;Map<String,Object>x=chAuth.open(raw);if(!validChallenge(x))throw new IOException("challenge state");return x;}
 void live(Pair p,Map<String,Object>x)throws Exception{if(!validLive(x))throw new IOException("live state");p.live(liveAuth.seal(x));}
 void ch(Pair p,Map<String,Object>x)throws Exception{if(!validChallenge(x))throw new IOException("challenge state");p.challenge(chAuth.seal(x));}
 static boolean active(Map<String,Object>x){return x!=null&&"export_proposal".equals(x.get("mode"))&&x.get("pending") instanceof Map;}
 static boolean current(Map<String,Object>r,Map<String,Object>x)throws Exception{return active(x)&&same(r.get("ticket"),ticket(x))&&r.get("pending_id").equals(obj(x.get("pending")).get("id"))&&r.get("receipt_sha").equals(digest(x.get("receipt")));}
 static boolean validEvent(String id,String text){return id(id)&&text!=null&&!text.isEmpty()&&text.codePointCount(0,text.length())<=1000&&ProjectReadPolicy.scrub(text).equals(text);}
 void initializeReadReceipt(Map<String,Object> row)throws Exception{store.transaction(p->{if(p.live()!=null||p.challenge()!=null||!active(row))throw new IOException("already active");live(p,row);return null;});}
 Map<String,Object> beginIngress(String id,String text)throws Exception{
  if(!validEvent(id,text))throw new IOException("event");
  return store.transaction(p->{Map<String,Object>old=ch(p),x=live(p);
   if(!active(x)){if(old!=null&&one(old.get("status"),"awaiting_advice","open")){old.put("status","invalidated");ch(p,old);}return null;}
   Map<String,Object>r=map("version",VERSION,"epoch",old==null?1L:n(old,"epoch")+1,"id",uuid(),"ticket",ticket(x),"receipt_sha",digest(x.get("receipt")),"pending_id",obj(x.get("pending")).get("id"),"ingress_id",id,"ingress_sha",textSha(text),"status","awaiting_advice","expires",now.getAsLong()+120,"question","uncertain");ch(p,r);return map("id",r.get("id"),"epoch",r.get("epoch"),"ingress_id",id,"ingress_sha",r.get("ingress_sha"));
  });
 }
 Map<String,Object> finishAdvisory(Map<String,Object>handle,String id,String text,String role,double score,double margin)throws Exception{
  if(!validEvent(id,text)||handle==null)return map("kind","superseded");
  return store.transaction(p->{Map<String,Object>r=ch(p),x=live(p);
   if(r==null||!"awaiting_advice".equals(r.get("status"))||!same(handle,map("id",r.get("id"),"epoch",r.get("epoch"),"ingress_id",r.get("ingress_id"),"ingress_sha",r.get("ingress_sha")))||!id.equals(r.get("ingress_id"))||!textSha(text).equals(r.get("ingress_sha"))||n(r,"expires")<now.getAsLong()||!current(r,x))return map("kind","superseded");
   boolean confident="cancel".equals(role)&&Double.isFinite(score)&&Double.isFinite(margin)&&score>=.50&&margin>=.15;r.put("status","open");r.put("question",confident?"cancel":"uncertain");ch(p,r);
   return map("kind","choice","id",r.get("id"),"epoch",r.get("epoch"),"text",confident?"Anulować oczekujący zapis i pokazać różnice w rozmowie?":"Co zrobić z oczekującym zapisem?","options",Arrays.asList(map("id","cancel_output","label",CANCEL),map("id","keep_task","label",KEEP)));
  });
 }
 private Map<String,Object> reduce(Pair p,Map<String,Object>x)throws Exception{
  Map<String,Object>receipt=obj(x.get("receipt"));boolean same;
  try{same=current.unchanged(copy(receipt));}catch(Exception drift){same=false;}
  String mode=same?"chat_only":"needs_fresh";Map<String,Object>n=map("incarnation",uuid(),"generation",n(x,"generation")+1,"project",x.get("project"),"goal_sha",textSha(CANCEL),"mode",mode,"receipt",receipt,"pending",null,"revoked",map("incarnation",x.get("incarnation"),"proposal_id",obj(x.get("pending")).get("id")));n.put("plan_sha",planSha(n));live(p,n);
  return map("kind","cancelled","text",same?"Zapis anulowany. "+s(receipt,"report"):"Zapis anulowany. Pliki zmieniły się; poprzednie porównanie nie jest aktualne.","ticket",ticket(n));
 }
 // Host UI control path only; not a model tool API.
 Map<String,Object> choose(String challengeId,String choice,String controlEvent)throws Exception{
  if(!id(controlEvent)||!one(choice,"cancel_output","keep_task"))throw new IOException("host control");
  return store.transaction(p->{Map<String,Object>r=ch(p),x=live(p);if(r==null||!"open".equals(r.get("status"))||!r.get("id").equals(challengeId)||r.get("ingress_id").equals(controlEvent)||n(r,"expires")<now.getAsLong()||!current(r,x))throw new IOException("stale choice");
   r.put("status","consumed");ch(p,r);return "keep_task".equals(choice)?map("kind","kept","text","Nie zmieniam zadania; zapis nie został wykonany."):reduce(p,x);
  });
 }
 Map<String,Object> directCancel(Map<String,Object>expected,String event)throws Exception{
  if(!id(event))throw new IOException("host event");
  return store.transaction(p->{Map<String,Object>x=live(p),r=ch(p);if(!active(x)||!same(expected,ticket(x)))throw new IOException("stale control");if(r!=null&&one(r.get("status"),"open","awaiting_advice")){r.put("status","invalidated");ch(p,r);}return reduce(p,x);});
 }
 boolean proposalComplete(Map<String,Object>old,String proposal,byte[] preview)throws Exception{
  return store.transaction(p->{Map<String,Object>x=live(p);if(!active(x)||!same(old,ticket(x)))return false;Map<String,Object>pending=obj(x.get("pending"));if(!proposal.equals(pending.get("id"))||!"waiting".equals(pending.get("status"))||!digestBytes(preview).equals(obj(x.get("receipt")).get("report_sha")))return false;pending.put("status","proposal_ready");pending.put("preview_sha",digestBytes(preview));live(p,x);return true;});
 }
 boolean authorizeWrite(){return false;}
}
