package pl.localagent.ai;
import org.json.*;import java.nio.file.*;import java.util.*;
public class ProgramAdviceProbe070 {
 public static void main(String[] args)throws Exception{
  JSONObject f=new JSONObject(new String(Files.readAllBytes(Paths.get(args[0])),java.nio.charset.StandardCharsets.UTF_8));
  JSONObject g=ProgramAdvice070.manual(f);
  if(!ProgramAdvice070.preview(g).contains("Liczba dni*Kilometry dziennie"))throw new AssertionError(ProgramAdvice070.preview(g));
  byte[] template=Files.readAllBytes(Paths.get(args[1]));String project=String.join("",Collections.nCopies(64,"1")),request=String.join("",Collections.nCopies(64,"2"));
  ProgramPilot070 p=new ProgramPilot070(true);ProgramPilot070.Scope scope=new ProgramPilot070.Scope(project,1,1,request);
  ProgramPilot070.Advisory av=p.prepare(scope,g,true,100);
  ProgramPilot070.Review re=p.select(template,scope,av.token,g,true,101,()->false,(i,t,s)->{});
  if(!FlowProgram070.verifySource(template,re.source))throw new AssertionError();
  ProgramPilot070.Kept kept=p.keep(template,scope,re.token,re.sourceSha,true,102);
  if(!Arrays.equals(kept.source,re.source))throw new AssertionError();
  JSONObject marker=ProgramReceipt070.marker(project,"Cel",kept.anchor,GoalContract068.digest(g),re.sourceSha+".zip");
  byte[] key=new byte[32];new java.security.SecureRandom().nextBytes(key);Portable070.Auth auth=new Portable070.Auth(key,"BobAI/program-pilot070/receipt/1\u0000");
  Map<String,Object> value=Portable070.obj(Portable070.parse(marker.toString()));String signed=auth.seal(value);
  if(!value.equals(auth.open(signed)))throw new AssertionError();
  try{auth.open(signed.replace(project,request));throw new AssertionError("tamper");}catch(java.io.IOException expected){}
  f.getJSONArray("inputs").getJSONObject(1).put("label","Liczba dni");try{ProgramAdvice070.manual(f);throw new AssertionError("ambiguous");}catch(IllegalArgumentException expected){}
  System.out.println("PASS JVM actual visual form→verified source→keep and HMAC tamper hold, duplicate input hold");
 }
}
