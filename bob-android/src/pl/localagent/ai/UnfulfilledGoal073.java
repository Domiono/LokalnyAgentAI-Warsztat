package pl.localagent.ai;
import java.nio.charset.StandardCharsets;
import java.security.MessageDigest;
import java.util.regex.Pattern;
import org.json.*;
/** Exact adjacent unfulfilled-goal continuity. No model/tool/replay authority. */
final class UnfulfilledGoal073{
 static final String KEY="unmet_goal073", KIND="interrupted_generation", NEEDS="needs_design", CHOICE="needs_choice", STATUS="idle_status077";
 static final String DECISION="unmet_choice075",DISCARDED="discarded";
 static final String SELECTED_NOTICE="Wybrano dalszy ciąg tego niezrealizowanego celu. Nie powstał model ani nie uruchomiono narzędzia.";
 static final String DISCARDED_NOTICE="Zakończono niezrealizowany cel. Historia pozostała; niczego nie uruchomiono ani nie usunięto.";
 static final String NOTICE="Nie powstał model 3D. Ten profil używa gotowych szablonów; ten model wymaga dalszego dopracowania. Możesz ręcznie ułożyć bryły i wymiary w lokalnym Warsztacie 3D (test); nie uruchamiam go bez nowego wyboru.";
 static final String MISSING="Nie mam potwierdzonego wykonania tego zadania. Podaj wprost, co mam kontynuować; niczego nie uruchomiłem.";
 static final String ADVISORY_KIND="Czy chodzi Ci o przygotowanie modelu 3D? Doprecyzuj oczekiwany efekt. Nie uruchomiłem generatora.";
 private static final Pattern BARE=Pattern.compile("^(?:(?:a|no|to|teraz|prosze|jeszcze|dobrze)[ ,]+){0,4}(?:dopracuj|kontynuuj|rozwin|popraw|sprobuj(?: ponownie| jeszcze raz)?|wznow|co dalej)(?: to)?$");
 static boolean continuation(String text){
  if(text==null||text.trim().isEmpty()||text.codePointCount(0,text.length())>120||PersonalMemory.sensitive(text)||!ProjectReadPolicy.scrub(text).equals(text))return false;
  String t=NaturalChat.fold(text).replaceAll("\\s+"," ").trim().replaceFirst("[ .!?]+$","");
  return BARE.matcher(t).matches()||NaturalChat.writingFollowup(text,"writing");
 }
 static String explanation(String text){return text==null?null:Dialogue059.clarifyTemplate(text,NOTICE);}
 static boolean reference(String text){return continuation(text)||text!=null&&explanation(text)!=null;}
 static String response(String goal,String text){String note=explanation(text);return "Nadal chodzi o polecenie: „"+goal+"”. "+(note==null?"":note+" ")+NOTICE;}
 static boolean candidate(JSONObject anchor,String text){return anchor!=null&&anchor.has(KEY)&&reference(text);}
 static boolean quotedAntecedent(JSONObject anchor,String text){
  if(anchor==null||!anchor.has(KEY)||!safe(text))return false;
  java.util.regex.Matcher m=Pattern.compile("([\"„“«][^\"”»\\n]{1,120}[\"”»])\\s+to\\s+(.+)",Pattern.CASE_INSENSITIVE|Pattern.UNICODE_CASE).matcher(text.trim());
  if(!m.matches())return false;
  String quote=m.group(1),tail=m.group(2),t=NaturalChat.fold(tail);
  char open=quote.charAt(0),close=quote.charAt(quote.length()-1);
  if(close!=(open=='"'?'"':open=='«'?'»':'”'))return false;
  if(!tail.endsWith("?")||tail.indexOf('?')!=tail.length()-1||tail.indexOf(';')>=0||tail.indexOf('!')>=0||!Pattern.compile("\\b(?:co|jak|dlaczego|czemu|czy|gdzie|kiedy|ktory|ktora|ktore)\\b").matcher(t).find())return false;
  if(CodingGoalHost068.EXTERNAL.matcher(t).find())return false;
  return !ConversationFailure070.unresolvedReference(quote+" "+tail);
 }
 static boolean safe(String s){return s!=null&&!s.isEmpty()&&s.codePointCount(0,s.length())<=300&&!PersonalMemory.sensitive(s)&&ProjectReadPolicy.scrub(s).equals(s)&&s.codePoints().noneMatch(c->c<32)&&StandardCharsets.UTF_8.newEncoder().canEncode(s);}
 static String sha(String s)throws Exception{byte[] b=MessageDigest.getInstance("SHA-256").digest(s.getBytes(StandardCharsets.UTF_8));StringBuilder out=new StringBuilder();for(byte x:b)out.append(String.format(java.util.Locale.ROOT,"%02x",x&255));return out.toString();}
 static JSONObject plain()throws JSONException{return new JSONObject().put("kind",KIND);}
 static JSONObject mark(String project,String text,String root,int depth)throws Exception{return mark(project,text,root,depth,NEEDS);}
 static JSONObject mark(String project,String text,String root,int depth,String state)throws Exception{
  if(!safe(text))return plain();
  return plain().put(KEY,new JSONObject().put("project",project).put("goal_sha",root==null?sha(text):root).put("turn_sha",sha(text)).put("status",state).put("depth",depth));
 }
 static class Resolved{final String text;final JSONObject anchor;Resolved(String t,JSONObject a){text=t;anchor=a;}}
 static Resolved missing()throws JSONException{return new Resolved(MISSING,plain());}
 static boolean exact(JSONObject a,JSONObject expected){
  if(a==null||a.length()!=2||!KIND.equals(a.optString("kind")))return false;
  JSONObject x=a.optJSONObject(KEY),y=expected.optJSONObject(KEY);if(x==null||y==null||x.length()!=5)return false;
  for(String k:new String[]{"project","goal_sha","turn_sha","status"})if(!(x.opt(k) instanceof String)||!x.optString(k).equals(y.optString(k)))return false;
  return x.opt("depth") instanceof Integer&&x.optInt("depth")==y.optInt("depth");
 }
 static String statusResponse(String goal){return TaskStatus067.IDLE+"\nOstatnie niezakończone polecenie: „"+goal+"”. Nie powstał model 3D. Niczego nie uruchomiłem.";}
 static String reviewResponse(String goal){return "Ostatnie niezakończone polecenie: „"+goal+"”. Nie powstał model 3D. Czy nowa wiadomość dotyczy tego zadania, czy rozpoczynamy inne? Niczego nie uruchomiłem.";}
 static JSONObject decidedMarker(JSONObject base,String action)throws Exception{
  if(base==null||base.length()!=2||!KIND.equals(base.optString("kind"))||base.optJSONObject(KEY)==null||!CHOICE.equals(base.optJSONObject(KEY).optString("status"))||(!"continue".equals(action)&&!"discard".equals(action)))return null;
  return new JSONObject(base.toString()).put(DECISION,new JSONObject().put("version",1).put("action",action).put("receipt_sha",GoalContract068.digest(base)));
 }
 static final class Bound{
  final String goal,root,state,lastAction,current;final int depth;final java.util.List<String> confirmed;
  Bound(String goal,String root,int depth,String state,java.util.List<String> confirmed,String lastAction,String current){this.goal=goal;this.root=root;this.depth=depth;this.state=state;this.confirmed=confirmed;this.lastAction=lastAction;this.current=current;}
 }
 static Bound verifiedContext(JSONArray history,String project)throws Exception{
  if(history==null||history.length()<2)return null;
  JSONObject latestRow=history.optJSONObject(history.length()-1);
  if(latestRow==null||latestRow.optBoolean("context_reset"))return null;
  JSONObject latest=latestRow.optJSONObject("anchor"),prior=latest==null?null:latest.optJSONObject(KEY);
  if(prior==null||prior.length()!=5||!(prior.opt("depth") instanceof Integer)||!project.equals(prior.optString("project")))return null;
  String state=prior.optString("status");
  if(!NEEDS.equals(state)&&!CHOICE.equals(state)&&!STATUS.equals(state))return null;
  int depth=prior.optInt("depth",-1);if(depth<0||depth>4)return null;
  String root=prior.optString("goal_sha"),goal=null,lastState=null,lastAction=null,current=null;
  java.util.List<String> confirmed=new java.util.ArrayList<>();
  for(int i=0;i<=depth;i++){
   int j=history.length()-2*(depth-i+1);if(j<0)return null;
   JSONObject u=history.optJSONObject(j),a=history.optJSONObject(j+1);
   if(u==null||a==null||!"user".equals(u.optString("role"))||!"assistant".equals(a.optString("role"))||u.optBoolean("context_reset")||a.optBoolean("context_reset")||!(u.opt("content") instanceof String)||!safe(u.optString("content")))return null;
   String turn=u.optString("content");current=turn;
   JSONObject marker=a.optJSONObject("anchor"),meta=marker==null?null:marker.optJSONObject(KEY);
   String rowState=meta==null?"":meta.optString("status");
   if(!NEEDS.equals(rowState)&&!CHOICE.equals(rowState)&&!STATUS.equals(rowState))return null;
   JSONObject base=mark(project,turn,root,i,rowState);String action=null;
   if(!exact(marker,base)){
    JSONObject side=marker==null?null:marker.optJSONObject(DECISION);
    if(side==null||!(side.opt("version") instanceof Integer)||side.optInt("version")!=1)return null;
    action=side.optString("action");
    JSONObject expected=decidedMarker(base,action);
    if(expected==null||!GoalContract068.canonical(expected).equals(GoalContract068.canonical(marker)))return null;
    if("discard".equals(action)&&i!=depth)return null;
   }
   if(i==0){goal=turn;if(!NEEDS.equals(rowState)||!sha(goal).equals(root)||!NOTICE.equals(a.optString("content")))return null;}
   else if(NEEDS.equals(rowState)){
    if(CHOICE.equals(lastState)||!reference(turn)||!response(goal,turn).equals(a.optString("content")))return null;
   }else if(STATUS.equals(rowState)){
    if(!NEEDS.equals(lastState)||!TaskStatus067.request(turn)||!statusResponse(goal).equals(a.optString("content")))return null;
   }else if(!reviewResponse(goal).equals(a.optString("content")))return null;
   if("continue".equals(action)){confirmed.add(turn);lastState=NEEDS;}
   else if("discard".equals(action))lastState=DISCARDED;
   else lastState=STATUS.equals(rowState)?NEEDS:rowState;
   lastAction=action;
  }
  return new Bound(goal,root,depth,lastState,confirmed,lastAction,current);
 }
 static Bound verifiedGoal(JSONArray history,String project)throws Exception{
  Bound b=verifiedContext(history,project);return b==null||DISCARDED.equals(b.state)?null:b;
 }
 static JSONObject decide(JSONArray history,String project,String action)throws Exception{
  Bound b=verifiedContext(history,project);if(b==null||!CHOICE.equals(b.state)||b.lastAction!=null)return null;
  return decidedMarker(history.getJSONObject(history.length()-1).getJSONObject("anchor"),action);
 }
 static Resolved review(JSONArray history,String project,String text)throws Exception{
  if(!safe(text))return null;
  Bound b=verifiedGoal(history,project);if(b==null)return null;
  return new Resolved(reviewResponse(b.goal),b.depth>=4?plain():mark(project,text,b.root,b.depth+1,CHOICE));
 }
 static Resolved resolve(JSONArray history,String project,String text)throws Exception{
  if(!reference(text))return null;
  if(history==null||history.length()==0)return continuation(text)?missing():null;
  JSONObject last=history.optJSONObject(history.length()-1);
  if(last!=null&&last.optBoolean("context_reset"))return continuation(text)?missing():null;
  if(history.length()<2)return null;
  JSONObject latest=last==null?null:last.optJSONObject("anchor");
  if(latest==null||!latest.has(KEY))return null;
  Bound b=verifiedGoal(history,project);if(b==null)return missing();
  if(CHOICE.equals(b.state)){Resolved r=review(history,project,text);return r==null?missing():r;}
  return new Resolved(response(b.goal,text),b.depth>=4?plain():mark(project,text,b.root,b.depth+1));
 }
}
