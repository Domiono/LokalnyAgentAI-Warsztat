package pl.localagent.ai;
import java.nio.file.*;import java.nio.charset.StandardCharsets;import java.util.*;import java.io.*;import org.json.*;
public final class DocumentProgramHostProbe071 {
 interface Check{void run()throws Exception;}
 static void hold(Check c)throws Exception{try{c.run();throw new AssertionError("not held");}catch(Exception expected){}}
 static void eq(boolean b){if(!b)throw new AssertionError();}
 static byte[] read(String path)throws Exception{return Files.readAllBytes(Paths.get(path));}
 public static void main(String[] args)throws Exception{
  byte[] tpl=read(args[0]),num=read(args[1]);JSONObject form=new JSONObject(new String(read(args[2]),StandardCharsets.UTF_8));JSONObject goal=DocumentManual071.manual(form);
  eq(GoalContract068.canonical(goal).equals(new String(read(args[3]),StandardCharsets.UTF_8)));eq(ProgramBackend071.preview(goal).contains("DOCX: tylko treść"));
  String p=ArtifactPhoto.sha("project".getBytes()),q=ArtifactPhoto.sha("request".getBytes());ProgramPilot070.Scope s=new ProgramPilot070.Scope(p,1,1,q),changed=new ProgramPilot070.Scope(p,1,2,q);
  ProgramPilot070 off=new ProgramPilot070();hold(()->off.prepare(s,goal,true,0));ProgramPilot070 pilot=new ProgramPilot070(true);
  ProgramPilot070.Advisory a=pilot.prepare(s,goal,true,0);
  JSONObject bad=new JSONObject(form.toString());bad.getJSONArray("operations").getJSONObject(1).put("literal","password=secret");hold(()->DocumentManual071.manual(bad));
  JSONObject ctrl=new JSONObject(goal.toString()).put("title","X\u0085Y");hold(()->ProgramBackend071.compile(ctrl));
  JSONObject nbsp=new JSONObject(goal.toString()).put("title","\u00a0X");hold(()->ProgramBackend071.compile(nbsp));
  JSONObject wrong=new JSONObject(goal.toString()).put("network","public");hold(()->pilot.prepare(s,wrong,true,1));
  ProgramPilot070.Review r=pilot.select(tpl,s,a.token,goal,true,2,()->false,(i,t,e)->{});
  hold(()->pilot.keep(tpl,s,r.token,r.sourceSha,false,3));eq(ProgramBackend071.verify(tpl,r.source));eq(!ProgramBackend071.verify(num,r.source));
  ProgramPilot070.Kept kept=pilot.keep(tpl,s,r.token,r.sourceSha,true,4);eq(DocumentFlowSource070.KIND.equals(kept.anchor.getString("kind")));
  hold(()->pilot.keep(tpl,s,r.token,r.sourceSha,true,5));Files.write(Paths.get(args[4]),kept.source);
  ProgramPilot070.Advisory b=pilot.prepare(s,goal,true,6);hold(()->pilot.select(tpl,changed,b.token,goal,true,7,()->false,(i,t,e)->{}));
  ProgramPilot070.Advisory c=pilot.prepare(s,goal,true,8);hold(()->pilot.select(num,s,c.token,goal,true,9,()->false,(i,t,e)->{}));
  ProgramPilot070.Advisory d=pilot.prepare(s,goal,true,10);boolean[] stop={false};hold(()->pilot.select(tpl,s,d.token,goal,true,11,()->stop[0],(i,t,e)->{if("verified".equals(e))stop[0]=true;}));
  ProgramPilot070.Advisory e=pilot.prepare(s,goal,true,12);ProgramPilot070.Review f=pilot.select(tpl,s,e.token,goal,true,13,()->false,(i,t,v)->{});pilot.beforeLegacyTurn();hold(()->pilot.keep(tpl,s,f.token,f.sourceSha,true,14));
  byte[] tampered=kept.source.clone();tampered[100]^=1;eq(!ProgramBackend071.verify(tpl,tampered));
  JSONObject wrongKind=new JSONObject(kept.anchor.toString()).put("kind",FlowProgram070.KIND);eq(!GoalContract068.canonical(wrongKind).equals(GoalContract068.canonical(ProgramBackend071.anchor(tpl,kept.source))));
  byte[] key=new byte[32];new java.security.SecureRandom().nextBytes(key);String domain="BobAI/program-pilot070/receipt/1\u0000",request="Czytaj protokol i zestawienie";String sha=kept.anchor.getString("source_sha"),archive=sha+".zip",graph=GoalContract068.digest(goal);
  Portable070.Auth auth=new Portable070.Auth(key,domain);JSONObject marker=ProgramReceipt070.marker(p,request,kept.anchor,graph,archive);String receipt=auth.seal(Portable070.obj(Portable070.parse(marker.toString())));
  JSONArray h=new JSONArray().put(new JSONObject().put("role","user").put("content",request)).put(new JSONObject().put("role","assistant").put("content",ProgramBackend071.message(goal)).put("anchor",kept.anchor).put("archive",archive).put(ProgramReceipt070.KEY,receipt));
  ProgramReceipt070.verifyHistory(new JSONArray(h.toString()),new Portable070.Auth(key,domain),p,archive,kept.anchor,graph);
  hold(()->ProgramReceipt070.verifyHistory(h,new Portable070.Auth(new byte[32],domain),p,archive,kept.anchor,graph));
  hold(()->ProgramReceipt070.verifyHistory(h,auth,q,archive,kept.anchor,graph));
  hold(()->ProgramReceipt070.verifyHistory(h,auth,p,archive,wrongKind,graph));
  JSONArray changedH=new JSONArray(h.toString());changedH.getJSONObject(0).put("content","different");hold(()->ProgramReceipt070.verifyHistory(changedH,auth,p,archive,kept.anchor,graph));
  JSONArray reset=new JSONArray(h.toString()).put(new JSONObject().put("context_reset",true));hold(()->ProgramReceipt070.verifyHistory(reset,auth,p,archive,kept.anchor,graph));
  JSONArray duplicate=new JSONArray(h.toString()).put(h.getJSONObject(0)).put(h.getJSONObject(1));hold(()->ProgramReceipt070.verifyHistory(duplicate,auth,p,archive,kept.anchor,graph));
  JSONArray tamper=new JSONArray(h.toString());tamper.getJSONObject(1).put(ProgramReceipt070.KEY,"forged");hold(()->ProgramReceipt070.verifyHistory(tamper,auth,p,archive,kept.anchor,graph));
  System.out.println("PASS typed document host manual graph, source proof, opt-in and separate keep, stale/cancel/wrong backend, exact HMAC restart, wrong key/project/turn/kind, reset/duplicate/tamper held");
 }
}
