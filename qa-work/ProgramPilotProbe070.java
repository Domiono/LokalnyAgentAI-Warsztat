package pl.localagent.ai;
import java.nio.file.*;import java.nio.charset.StandardCharsets;import org.json.*;
public final class ProgramPilotProbe070{
 interface Check{void run()throws Exception;}
 static void hold(Check c)throws Exception{try{c.run();throw new AssertionError("not held");}catch(java.io.IOException expected){}}
 static void eq(boolean b){if(!b)throw new AssertionError();}
 public static void main(String[] args)throws Exception{
  byte[] tpl=Files.readAllBytes(Paths.get(args[0]));JSONObject goal=new JSONObject(new String(Files.readAllBytes(Paths.get(args[1])),StandardCharsets.UTF_8));
  String p=ArtifactPhoto.sha("project".getBytes()),q=ArtifactPhoto.sha("request".getBytes());ProgramPilot070.Scope s=new ProgramPilot070.Scope(p,1,1,q),changed=new ProgramPilot070.Scope(p,2,2,q);
  ProgramPilot070 off=new ProgramPilot070();hold(()->off.prepare(s,goal,true,0));
  ProgramPilot070 pilot=new ProgramPilot070(true);ProgramPilot070.Advisory a=pilot.prepare(s,goal,true,0);
  ProgramPilot070.Review r=pilot.select(tpl,s,a.token,goal,true,1,()->false,(i,t,e)->{});
  eq(FlowProgram070.verifySource(tpl,r.source));
  ProgramPilot070.Kept kept=pilot.keep(tpl,s,r.token,r.sourceSha,true,2);eq(FlowProgram070.verifySource(tpl,kept.source));
  hold(()->pilot.keep(tpl,s,r.token,r.sourceSha,true,3));
  ProgramPilot070.Advisory b=pilot.prepare(s,goal,true,0);hold(()->pilot.select(tpl,changed,b.token,goal,true,1,()->false,(i,t,e)->{}));
  ProgramPilot070.Advisory c=pilot.prepare(s,goal,true,0);hold(()->pilot.select(tpl,s,c.token,goal,true,1,()->true,(i,t,e)->{}));
  ProgramPilot070.Advisory d=pilot.prepare(s,goal,true,0);ProgramPilot070.Review e=pilot.select(tpl,s,d.token,goal,true,1,()->false,(i,t,v)->{});pilot.beforeLegacyTurn();hold(()->pilot.keep(tpl,s,e.token,e.sourceSha,true,2));
  ProgramPilot070.Advisory late=pilot.prepare(s,goal,true,0);boolean[] stop={false};hold(()->pilot.select(tpl,s,late.token,goal,true,1,()->stop[0],(i,t,v)->{if("verified".equals(v))stop[0]=true;}));
  // Foreign callbacks must never consume the newest owned proposal.
  ProgramPilot070.Advisory old=pilot.prepare(s,goal,true,100);
  try{pilot.prepare(s,new JSONObject(),true,101);throw new AssertionError("invalid graph");}catch(Exception expected){}
  ProgramPilot070.Review oldReview=pilot.select(tpl,s,old.token,goal,true,102,()->false,(i,t,v)->{});
  ProgramPilot070.Advisory fresh=pilot.prepare(s,goal,true,103);
  hold(()->pilot.select(tpl,s,old.token,goal,true,104,()->false,(i,t,v)->{}));
  hold(()->pilot.keep(tpl,s,oldReview.token,oldReview.sourceSha,true,104));
  ProgramPilot070.Review current=pilot.select(tpl,s,fresh.token,goal,true,105,()->false,(i,t,v)->{});
  hold(()->pilot.keep(tpl,s,oldReview.token,oldReview.sourceSha,true,106));
  eq(java.util.Arrays.equals(pilot.keep(tpl,s,current.token,current.sourceSha,true,106).source,kept.source));
  ProgramPilot070.Advisory owned=pilot.prepare(s,goal,true,107);
  ProgramPilot070.Review ownedReview=pilot.select(tpl,s,owned.token,goal,true,108,()->false,(i,t,v)->{});
  hold(()->pilot.keep(tpl,s,ownedReview.token,"bad",true,109));hold(()->pilot.keep(tpl,s,ownedReview.token,ownedReview.sourceSha,true,110));
  ProgramPilot070.Advisory replaced=pilot.prepare(s,goal,true,111);final ProgramPilot070.Advisory[] replacement=new ProgramPilot070.Advisory[1];
  hold(()->pilot.select(tpl,s,replaced.token,goal,true,112,()->false,(i,t,v)->{if(replacement[0]==null)replacement[0]=pilot.prepare(s,goal,true,112);}));
  eq(replacement[0]!=null);ProgramPilot070.Review newer=pilot.select(tpl,s,replacement[0].token,goal,true,113,()->false,(i,t,v)->{});
  eq(java.util.Arrays.equals(pilot.keep(tpl,s,newer.token,newer.sourceSha,true,114).source,kept.source));
  System.out.println("PROGRAM_PILOT070_JVM_OWNERSHIP_GATES_OK");
  System.out.println("PROGRAM_PILOT070_JVM_7_GATES_OK");
 }
}
