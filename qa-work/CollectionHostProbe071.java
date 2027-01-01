package pl.localagent.ai;
import java.nio.file.*;import java.nio.charset.StandardCharsets;import java.util.*;import org.json.*;
public final class CollectionHostProbe071 {
 interface Check{void run()throws Exception;}
 static void hold(Check c)throws Exception{try{c.run();throw new AssertionError("not held");}catch(Exception expected){}}
 static void eq(boolean b){if(!b)throw new AssertionError();}
 static byte[] read(String f)throws Exception{return Files.readAllBytes(Paths.get(f));}static String text(String f)throws Exception{return new String(read(f),StandardCharsets.UTF_8);}
 public static void main(String[] args)throws Exception{
  byte[] tpl=read(args[0]),doc=read(args[1]),num=read(args[2]);JSONObject f=new JSONObject(text(args[3])),goal=CollectionManual071.manual(f);eq(GoalContract068.canonical(goal).equals(text(args[4])));
  JSONArray fixtures=new JSONArray(text(args[5]));for(int i=0;i<fixtures.length();i++){JSONObject c=fixtures.getJSONObject(i);String raw=c.getJSONObject("response").toString(),profile=c.getString("profile"),objective=c.getString("objective");
   if(c.getBoolean("ok")){ProgramAdvisory071.Draft d=ProgramAdvisory071.parse(raw,profile,objective,c.getJSONArray("operations"));eq(GoalContract068.canonical(d.graph).equals(GoalContract068.canonical(c.getJSONObject("response").getJSONObject("graph"))));eq(d.evidence.contains("nie dowodzą poprawności zamiaru"));}
   else hold(()->ProgramAdvisory071.parse(raw,profile,objective,c.getJSONArray("operations")));
  }
  hold(()->ProgramAdvisory071.parse("{\"graph\":{},\"graph\":{},\"evidence\":[]}","collection",fixtures.getJSONObject(0).getString("objective"),fixtures.getJSONObject(0).getJSONArray("operations")));
  String p=ArtifactPhoto.sha("project".getBytes()),q=ArtifactPhoto.sha("request".getBytes());ProgramPilot070.Scope s=new ProgramPilot070.Scope(p,1,1,q),changed=new ProgramPilot070.Scope(p,1,2,q);
  ProgramPilot070 off=new ProgramPilot070();hold(()->off.prepare(s,goal,true,0));ProgramPilot070 pilot=new ProgramPilot070(true);
  ProgramPilot070.Advisory a=pilot.prepare(s,goal,true,0);ProgramPilot070.Review r=pilot.select(tpl,s,a.token,goal,true,1,()->false,(i,t,e)->{});eq(ProgramBackend071.verify(tpl,r.source)&&!ProgramBackend071.verify(doc,r.source)&&!ProgramBackend071.verify(num,r.source));
  hold(()->pilot.keep(tpl,s,r.token,r.sourceSha,false,2));ProgramPilot070.Kept kept=pilot.keep(tpl,s,r.token,r.sourceSha,true,2);eq(CollectionSource071.KIND.equals(kept.anchor.getString("kind")));Files.write(Paths.get(args[6]),kept.source);
  hold(()->pilot.keep(tpl,s,r.token,r.sourceSha,true,3));ProgramPilot070.Advisory b=pilot.prepare(s,goal,true,4);hold(()->pilot.select(tpl,changed,b.token,goal,true,5,()->false,(i,t,e)->{}));
  ProgramPilot070.Advisory c=pilot.prepare(s,goal,true,6);hold(()->pilot.select(doc,s,c.token,goal,true,7,()->false,(i,t,e)->{}));
  ProgramPilot070.Advisory old=pilot.prepare(s,goal,true,8),newer=pilot.prepare(s,goal,true,9);hold(()->pilot.select(tpl,s,old.token,goal,true,10,()->false,(i,t,e)->{}));ProgramPilot070.Review rr=pilot.select(tpl,s,newer.token,goal,true,11,()->false,(i,t,e)->{});pilot.beforeLegacyTurn();hold(()->pilot.keep(tpl,s,rr.token,rr.sourceSha,true,12));
  System.out.println("PASS JVM explicit collection form/source parity, fixture document/collection evidence guard, scope/wrong provider/old owner/cancel/keep gates. No actual model inference or Android device claim.");
 }
}
