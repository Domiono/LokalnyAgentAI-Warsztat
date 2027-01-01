package pl.localagent.ai;
import java.io.*;import java.util.*;import org.json.*;
import static pl.localagent.ai.Portable070.*;
/** Same original signed program archive, adjacent capability pointer only. No compiler/install/network on Android. */
final class ProgramHandoff071{
 static final String KIND="program_handoff071",KEY="program_handoff_receipt071",DOMAIN="BobAI/program-handoff071/1\u0000";
 static final String BAD="Nie potwierdziłem źródeł programu w tej rozmowie. Niczego nie zbudowałem ani nie zainstalowałem.";
 interface Verify{JSONObject source(String archive,JSONObject anchor)throws Exception;}
 static final class Source{
  final String archive,sha;final JSONObject anchor,goal;Source(String a,String h,JSONObject k,JSONObject g){archive=a;sha=h;anchor=k;goal=g;}
 }
 static boolean kind(JSONObject a){return a!=null&&(ProgramBackend071.kind(a)||KIND.equals(a.optString("kind")));}
 static Auth auth()throws Exception{return new Auth(ProgramReceipt070.auth(false).provider,DOMAIN);}
 static String command(String text,JSONObject a){
  if(!kind(a)||!GoalFlow068.validText(text))return null;
  String c=AppIntent069.classify(text,null,true);
  if(one(c,"build","build_info","status","test","install_info","hold"))return c;
  if(c==null&&ConversationFailure070.unresolvedReference(text))return "clarify";
  return null;
 }
 static void need(boolean ok)throws IOException{if(!ok)throw new IOException(BAD);}
 static Source current(JSONArray history,Auth auth,String project,Verify verify)throws Exception{
  int n=history.length();need(n>=1&&sha(project));JSONObject last=history.getJSONObject(n-1),anchor=last.optJSONObject("anchor");need(kind(anchor)&&"assistant".equals(last.optString("role"))&&!last.optBoolean("context_reset",false));
  JSONObject original=last;
  if(KIND.equals(anchor.optString("kind"))){
   need(n>=2);Map<String,Object> m=auth.open(last.getString(KEY));JSONObject u=history.getJSONObject(n-2);
   need(keys(m,"project","archive","source_sha","answer_sha","request_sha","actions")&&project.equals(m.get("project"))&&"user".equals(u.optString("role"))&&NativeReadPilot070.strHash(u.getString("content")).equals(m.get("request_sha"))&&NativeReadPilot070.strHash(last.getString("content")).equals(m.get("answer_sha")));
   need(same(obj(parse(anchor.toString())),map("kind",KIND,"source_archive",m.get("archive"),"source_sha",m.get("source_sha"))));
   String a=s(m,"archive"),h=s(m,"source_sha");original=null;
   for(int i=n-3;i>=0;i--){JSONObject r=history.optJSONObject(i);if(r==null||r.optBoolean("context_reset",false))break;JSONObject k=r.optJSONObject("anchor");
    if("assistant".equals(r.optString("role"))&&a.equals(r.optString("archive"))&&ProgramBackend071.kind(k)&&h.equals(k.optString("source_sha"))){need(original==null);original=r;}}
   need(original!=null);
  }
  JSONObject sourceAnchor=original.getJSONObject("anchor");String archive=original.getString("archive"),digest=sourceAnchor.getString("source_sha");
  need(ProgramBackend071.kind(sourceAnchor)&&"source_ready".equals(sourceAnchor.optString("build_state"))&&sha(digest)&&archive.equals(digest+".zip"));
  JSONObject g=verify.source(archive,sourceAnchor);need(g!=null&&ProgramBackend071.message(g).equals(original.getString("content")));
  return new Source(archive,digest,sourceAnchor,g);
 }
 static boolean downloadAllowed(JSONArray h,Auth auth)throws Exception{
  JSONObject last=h.getJSONObject(h.length()-1);JSONObject a=last.optJSONObject("anchor");return a!=null&&KIND.equals(a.optString("kind"))&&Boolean.TRUE.equals(auth.open(last.getString(KEY)).get("actions"));
 }
 static JSONArray reply(JSONArray history,String text,String command,Source source,Auth auth,String project)throws Exception{
  String desc="Potwierdzone źródła ZIP programu „"+source.goal.getString("title")+"”. Nie potwierdziłem gotowego APK.";
  String cap="Na telefonie nie potwierdziłem lokalnego zestawu SDK/JDK. Mogę przekazać te źródła; bez zestawu nie powstanie APK.";
  String answer;boolean actions=true;
  switch(command){
   case "build":case "build_info":answer=desc+" "+cap+" Nie instalowałem aplikacji.";break;
   case "status":answer=desc+" Możesz pobrać dokładnie te źródła.";break;
   case "test":answer=desc+" Potwierdziłem źródła, nie uruchomienie na telefonie. Nie testowałem instalacji ani działania urządzenia.";break;
   case "install_info":answer=desc+" Instalacja jest osobnym działaniem. Nie instalowałem aplikacji.";break;
   case "hold":answer=AppIntent069.HOLD;actions=false;break;
   case "clarify":answer=desc+" Czy chodzi o pobranie źródeł, lokalne przygotowanie APK czy informację o instalacji?";actions=false;break;
   default:throw new IOException(BAD);
  }
  need(GoalFlow068.validText(text));JSONArray next=ChatProtocol.append(ChatProtocol.append(history,"user",text),"assistant",answer);
  JSONObject last=next.getJSONObject(next.length()-1),a=new JSONObject().put("kind",KIND).put("source_archive",source.archive).put("source_sha",source.sha);
  last.put("anchor",a).put(KEY,auth.seal(map("project",project,"archive",source.archive,"source_sha",source.sha,"answer_sha",NativeReadPilot070.strHash(answer),"request_sha",NativeReadPilot070.strHash(text),"actions",actions)));
  return next;
 }
}
