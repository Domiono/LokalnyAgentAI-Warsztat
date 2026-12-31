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
  System.out.println("PROGRAM_PILOT070_JVM_7_GATES_OK");
 }
}
