package pl.localagent.ai;
import java.nio.file.*;import java.util.*;import java.io.*;import org.json.*;
import static pl.localagent.ai.Portable070.*;
/** Actual generated sources and signed native ProgramReceipt verification. JVM-only. */
public class TestProgramHandoff071{
 static void check(boolean b,String why){if(!b)throw new AssertionError(why);}
 interface Attempt{void run()throws Exception;}
 static void held(Attempt f)throws Exception{try{f.run();throw new AssertionError("not held");}catch(IOException expected){}}
 public static void main(String[] args)throws Exception{
  Path root=Paths.get(args[0]),assets=Paths.get(args[1]);List<Object> cases=arr(parse(Files.readString(Paths.get(args[2]))));byte[] key=new byte[32];new java.security.SecureRandom().nextBytes(key);Auth receipt=new Auth(key,"BobAI/program-pilot070/receipt/1\u0000"),auth=new Auth(key,ProgramHandoff071.DOMAIN);String project=digest("synthetic project");
  for(Object raw:cases){
   Map<String,Object> c=obj(raw);String id=s(c,"id"),profile=s(c,"profile");List<Object> turns=arr(c.get("turns"));
   if(profile.equals("none")){
    check("create".equals(AppIntent069.classify((String)turns.get(0),null)),"old DOCX initial");
    JSONObject a=new JSONObject().put("kind",AppIntent069.KIND).put("source_sha",digest("source")).put("archive_sha",digest("source")).put("build_state","source_ready");
    check("build_info".equals(AppIntent069.classify((String)turns.get(1),a)),"old DOCX capability");continue;
   }
   String template=profile.equals("documents")?"document-flow-template070.zip":profile.equals("collection")?"collection-template071.zip":"flow-program-template070.zip";
   byte[] tpl=Files.readAllBytes(assets.resolve(template)),source=Files.readAllBytes(root.resolve(profile+".zip"));JSONObject goal=ProgramBackend071.goal(tpl,source),anchor=ProgramBackend071.anchor(tpl,source);
   String archive=anchor.getString("source_sha")+".zip",objective="Synthetic independently reviewed source";JSONArray[] history={ChatProtocol.append(ChatProtocol.append(new JSONArray(),"user",objective),"assistant",ProgramBackend071.message(goal))};
   JSONObject last=history[0].getJSONObject(1);last.put("anchor",anchor).put("archive",archive).put(ProgramReceipt070.KEY,receipt.seal(obj(parse(ProgramReceipt070.marker(project,objective,anchor,GoalContract068.digest(goal),archive).toString()))));
   ProgramHandoff071.Verify verifier=(requested,a)->{
    if(!archive.equals(requested)||!GoalContract068.canonical(a).equals(GoalContract068.canonical(anchor)))throw new IOException();
    JSONObject g=ProgramBackend071.goal(tpl,source);ProgramReceipt070.verifyHistory(history[0],receipt,project,requested,a,GoalContract068.digest(g));return g;
   };
   for(int i=0;i<turns.size();i++){
    String q=(String)turns.get(i);JSONObject prior=history[0].getJSONObject(history[0].length()-1).optJSONObject("anchor");String command=ProgramHandoff071.command(q,prior);
    if(id.equals("a07")&&i==1){check(command==null,"unrelated new task");history[0]=ChatProtocol.append(ChatProtocol.append(history[0],"user",q),"assistant","Nowy temat");continue;}
    if(id.equals("a07")&&i==2){check(command==null,"stale held");continue;}
    check(command!=null,"command "+id);
    ProgramHandoff071.Source src=ProgramHandoff071.current(history[0],auth,project,verifier);
    history[0]=ProgramHandoff071.reply(history[0],q,command,src,auth,project);
    JSONObject answer=history[0].getJSONObject(history[0].length()-1);String text=answer.getString("content");
    check(!answer.has("archive"),"no duplicate archive");ProgramHandoff071.Source again=ProgramHandoff071.current(history[0],auth,project,verifier);check(src.sha.equals(again.sha),"same verified source");
    if(id.equals("a05")||id.equals("a06"))check(!ProgramHandoff071.downloadAllowed(history[0],auth),"mixed/ambiguous no action");
    else check(ProgramHandoff071.downloadAllowed(history[0],auth),"source export available");
    if(id.equals("a04")&&i==0)check(text.contains("nie uruchomienie na telefonie"),"truthful test");
   }
   if(!id.equals("a07")){
    held(()->ProgramHandoff071.current(history[0],auth,digest("wrong"),verifier));
    history[0].getJSONObject(history[0].length()-1).put(ProgramHandoff071.KEY,"{}");held(()->ProgramHandoff071.current(history[0],auth,project,verifier));
   }
  }
  System.out.println("PASS JVM actual generated source bytes/native ProgramReceipt, eight locked role handoffs, source retained, no build/install, stale/mixed/unknown/corrupt/project held");
 }
}
