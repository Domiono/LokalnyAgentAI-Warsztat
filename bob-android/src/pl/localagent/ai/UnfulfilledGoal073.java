package pl.localagent.ai;
import java.nio.charset.StandardCharsets;
import java.security.MessageDigest;
import java.util.regex.Pattern;
import org.json.*;
/** Exact adjacent unfulfilled-goal continuity. No model/tool/replay authority. */
final class UnfulfilledGoal073{
 static final String KEY="unmet_goal073", KIND="interrupted_generation", NEEDS="needs_design";
 static final String NOTICE="Nie powstał model 3D. Ten profil używa gotowych szablonów; ten model wymaga dalszego dopracowania. Możesz ręcznie ułożyć bryły i wymiary w lokalnym Warsztacie 3D (test); nie uruchamiam go bez nowego wyboru.";
 static final String MISSING="Nie mam potwierdzonego wykonania tego zadania. Podaj wprost, co mam kontynuować; niczego nie uruchomiłem.";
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
 static JSONObject mark(String project,String text,String root,int depth)throws Exception{
  if(!safe(text))return plain();
  return plain().put(KEY,new JSONObject().put("project",project).put("goal_sha",root==null?sha(text):root).put("turn_sha",sha(text)).put("status",NEEDS).put("depth",depth));
 }
 static class Resolved{final String text;final JSONObject anchor;Resolved(String t,JSONObject a){text=t;anchor=a;}}
 static Resolved missing()throws JSONException{return new Resolved(MISSING,plain());}
 static boolean exact(JSONObject a,JSONObject expected){
  if(a==null||a.length()!=2||!KIND.equals(a.optString("kind")))return false;
  JSONObject x=a.optJSONObject(KEY),y=expected.optJSONObject(KEY);if(x==null||y==null||x.length()!=5)return false;
  for(String k:new String[]{"project","goal_sha","turn_sha","status"})if(!(x.opt(k) instanceof String)||!x.optString(k).equals(y.optString(k)))return false;
  return x.opt("depth") instanceof Integer&&x.optInt("depth")==y.optInt("depth");
 }
 static Resolved resolve(JSONArray history,String project,String text)throws Exception{
  if(!reference(text))return null;
  if(history==null||history.length()==0)return continuation(text)?missing():null;
  JSONObject lastRow=history.optJSONObject(history.length()-1);
  if(lastRow!=null&&lastRow.optBoolean("context_reset"))return continuation(text)?missing():null;
  if(history.length()<2)return null;
  JSONObject last=history.optJSONObject(history.length()-1),latest=last==null?null:last.optJSONObject("anchor");
  if(latest==null||!latest.has(KEY))return null;
  JSONObject prior=latest.optJSONObject(KEY);
  if(prior==null||prior.length()!=5||!NEEDS.equals(prior.optString("status"))||!project.equals(prior.optString("project"))||!(prior.opt("depth") instanceof Integer))return missing();
  int depth=prior.optInt("depth",-1);if(depth<0||depth>4)return missing();
  String root=prior.optString("goal_sha");java.util.List<String[]> replies=new java.util.ArrayList<>();
  for(int i=depth;i>=0;i--){
   int j=history.length()-2*(depth-i+1);if(j<0)return missing();
   JSONObject u=history.optJSONObject(j),a=history.optJSONObject(j+1);
   if(u==null||a==null||!"user".equals(u.optString("role"))||!"assistant".equals(a.optString("role"))||u.optBoolean("context_reset")||a.optBoolean("context_reset")||!(u.opt("content") instanceof String)||!safe(u.optString("content")))return missing();
   String original=u.optString("content");if(!exact(a.optJSONObject("anchor"),mark(project,original,root,i)))return missing();
   if(i>0&&!reference(original))return missing();
   if(i>0)replies.add(new String[]{original,a.optString("content")});
   if(i==0){if(!sha(original).equals(root)||!NOTICE.equals(a.optString("content")))return missing();String answer=response(original,text);if(replies.stream().anyMatch(x->!response(original,x[0]).equals(x[1])))return missing();return new Resolved(answer,depth>=4?plain():mark(project,text,root,depth+1));}
  }
  return missing();
 }
}
