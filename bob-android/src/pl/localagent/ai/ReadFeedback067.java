package pl.localagent.ai;
import java.util.*;
import org.json.*;
/** Exact project/context/read-definition feedback, evidence-only, 30 days. */
final class ReadFeedback067{
 static final String KEY="read_feedback067",BAD="Nie zapisałem wyboru. Wybierz podobny zapamiętany odczyt i, przy potwierdzaniu trafności, wykonaj dokładnie zalecane lokalne polecenie z kompletnym wynikiem.",STALE="Wybór albo jego dowód jest już nieaktualny. Wybierz odczyt ponownie.";
 static final String ORDERED="ordered068";
 static final long TTL=30L*86400000L;static final int LIMIT=32768;
 static String request(String text){
  if(text==null||text.length()>160)return null;String t=NaturalChat.fold(text).replaceAll("[ .!?]+$","");
  if(Arrays.asList("ten zapamietany odczyt byl trafny","potwierdz trafnosc zapamietanego odczytu").contains(t))return "accept";
  if(Arrays.asList("odrzuc te zapamietana propozycje","ta zapamietana propozycja jest nietrafna").contains(t))return "reject";
  if(t.equals("usun wybory zapamietanych odczytow"))return "clear";
  if(t.equals("pokaz wybory zapamietanych odczytow"))return "list";return null;
 }
 static boolean sha(Object s){return s instanceof String&&ExampleMemory059.SHA.matcher((String)s).matches();}
 static String definition(JSONArray row)throws Exception{return ExampleMemory059.digest(row.toString());}
 static String context(String query)throws Exception{if(query==null||!IntentCorrections066.shape(query))return null;return ExampleMemory059.digest(ORDERED+"\n"+IntentCorrections066.clean(query).toLowerCase(Locale.ROOT));}
 static boolean ordered(JSONArray row){return row.length()==7&&ORDERED.equals(row.optString(6));}
 static String rowkey(String p,String c,String d)throws Exception{return ExampleMemory059.digest(p+"\n"+c+"\n"+d);}
 static void need(boolean b)throws Exception{if(!b)throw new java.io.IOException(BAD);}
 static JSONObject load(String raw)throws Exception{
  need(raw!=null&&raw.length()<=LIMIT);JsonFormat052.validate(raw);JSONObject d=new JSONObject(raw);need(d.length()<=60);
  for(Iterator<String> it=d.keys();it.hasNext();){String k=it.next();JSONArray r=d.getJSONArray(k);need((r.length()==6||r.length()==7&&(sha(r.get(6))||ordered(r)))&&sha(r.get(0))&&sha(r.get(1))&&sha(r.get(2))&&k.equals(rowkey(r.getString(0),r.getString(1),r.getString(2)))&&Arrays.asList("accept","reject").contains(r.get(3))&&(r.get(4) instanceof Integer||r.get(4) instanceof Long)&&r.getLong(4)>0&&r.getLong(4)<4102444800000L);
   need(r.getString(3).equals("accept")?sha(r.get(5)):r.isNull(5));
  }return d;
 }
 static boolean active(JSONArray r,long now)throws Exception{long age=now-r.getLong(4);return age>=0&&age<TTL;}
 static String preference(String raw,String project,String ctx,String df,long now)throws Exception{
  if(!sha(ctx))return null;JSONArray r=load(raw).optJSONArray(rowkey(project,ctx,df));return r!=null&&ordered(r)&&active(r,now)?r.getString(3):null;
 }
 static class Prior{final JSONObject anchor;final String manual,output;Prior(JSONObject a,String m,String o){anchor=a;manual=m;output=o;}}
 static Prior before(String mode,JSONArray history,JSONObject anchor,String project){
  if(!mode.equals("accept"))return new Prior(anchor,null,null);
  int n=history.length();if(n<3||anchor==null||!anchor.optString("kind").equals("project_read")||project==null||!project.equals(anchor.optString("project")))return new Prior(null,null,null);
  JSONObject last=history.optJSONObject(n-1),user=history.optJSONObject(n-2),selection=history.optJSONObject(n-3);
  if(last==null||user==null||selection==null||!last.optString("role").equals("assistant")||!user.optString("role").equals("user")||!selection.optString("role").equals("assistant")||last.optBoolean("context_reset")||user.optBoolean("context_reset")||selection.optBoolean("context_reset"))return new Prior(null,null,null);
  return new Prior(selection.optJSONObject("anchor"),user.optString("content"),last.optString("content"));
 }
 static JSONArray selected(String raw,String project,JSONObject a)throws Exception{
  if(a==null||!a.optString("kind").equals("local_chat_history")||!a.optString("scope").equals("intent_selected067")||!ORDERED.equals(a.optString("context_version"))||!project.equals(a.optString("project"))||!ExampleMemory059.digest(raw).equals(a.optString("version"))||!sha(a.opt("context"))||!sha(a.opt("definition"))||!(a.opt("key") instanceof String))return null;
  JSONObject rows=IntentCorrections066.load(raw).optJSONObject(project);JSONArray row=rows==null?null:rows.optJSONArray(a.getString("key"));
  if(row==null||!definition(row).equals(a.optString("definition"))||!IntentCorrections066.phraseOk(row.getString(0)))return null;
  IntentCorrections066.Target t=IntentCorrections066.target(row.getString(1));return t.fingerprint.equals(row.getString(2))?row:null;
 }
 static class Result{final String answer,updated;Result(String a,String u){answer=a;updated=u;}Result(String a){this(a,null);}}
 static Result apply(String raw,String lessonRaw,String project,String mode,Prior prior,ReadonlyBatch065.Reader reader,IntentCorrections066.Exists exists,long now)throws Exception{
  JSONObject d=load(raw);String answer;
  if(mode.equals("list")){
   int yes=0,no=0,legacy=0;for(Iterator<String> it=d.keys();it.hasNext();){JSONArray r=d.getJSONArray(it.next());if(r.getString(0).equals(project)&&active(r,now)){if(!ordered(r))legacy++;else if(r.getString(3).equals("accept"))yes++;else no++;}}
   return new Result("Wybory odczytów tego projektu (ważne 30 dni): trafne "+yes+", odrzucone "+no+". Dokładny wybór dotyczy tego samego sformułowania i definicji. Nie jest to trening wag."+(legacy>0?" Starsze wybory ("+legacy+") pozostają w pamięci, ale nie znam ich dokładnego sformułowania; potwierdź ponownie, aby zmienić ranking.":""));
  }
  JSONObject next=new JSONObject();
  if(mode.equals("clear")){
   for(Iterator<String> it=d.keys();it.hasNext();){String k=it.next();JSONArray r=d.getJSONArray(k);if(!r.getString(0).equals(project))next.put(k,r);}
   answer="Usunąłem wybory zapamiętanych odczytów tego projektu. Same skróty bez zmian.";
  }else{
   JSONArray row=selected(lessonRaw,project,prior.anchor);if(row==null)return new Result(BAD);
   IntentCorrections066.Target t=IntentCorrections066.target(row.getString(1));if(!exists.check(t.path))return new Result(STALE);
   String evidence=null;
   if(mode.equals("accept")){
    if(!row.getString(1).equals(prior.manual)||!RoutineBaseline065.validResult(t.plan.steps.get(0).kind,prior.output))return new Result(BAD);
    List<RoutineBaseline065.Observation> observed=RoutineBaseline065.observe(t.plan,reader);if(observed.size()!=1||observed.get(0).sha==null||!prior.output.equals(observed.get(0).result))return new Result(STALE);
    evidence=observed.get(0).sha;
   }else if(!mode.equals("reject"))return new Result(BAD);
   if(!exists.check(t.path))return new Result(STALE);
   for(Iterator<String> it=d.keys();it.hasNext();){String k=it.next();JSONArray r=d.getJSONArray(k);if(active(r,now))next.put(k,r);}
   String ctx=prior.anchor.getString("context"),df=prior.anchor.getString("definition"),key=rowkey(project,ctx,df);
   if(!next.has(key)&&next.length()>=60)return new Result("Pamięć wyborów odczytów jest pełna. Usuń wybory tego projektu albo poczekaj na wygaśnięcie.");
   JSONArray saved=new JSONArray().put(project).put(ctx).put(df).put(mode).put(now).put(evidence==null?JSONObject.NULL:evidence).put(ORDERED);next.put(key,saved);
   answer=(mode.equals("accept")?"Zapamiętałem trafny wybór na 30 dni. Potwierdziłem dokładny odczyt i kompletne zgodne dane; zapisałem tylko odciski.":"Zapamiętałem odrzucenie tej propozycji na 30 dni. To Twoja preferencja, nie dowód błędu narzędzia.")+" Dokładny wybór dotyczy tego samego sformułowania i tej samej definicji. Nie uruchamiam zapisanych odczytów.";
  }
  String updated=next.toString();load(updated);return new Result(answer,updated);
 }
}
