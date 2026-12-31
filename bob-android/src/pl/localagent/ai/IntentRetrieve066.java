package pl.localagent.ai;
import java.util.*;
import java.util.regex.*;
import org.json.*;
/** Explicit retrieval with conservative lexical relevance; selected recommendation, never auto execution. */
final class IntentRetrieve066{
 static final String BAD="Nie znalazłem bezpiecznego podobnego odczytu. Podaj krótkie pytanie o lokalny odczyt; nie zgaduję ani nie uruchamiam narzędzi.",
 STALE="Lista podobnych odczytów nie jest już aktualna. Ponownie poproś o podobny odczyt w tym projekcie.";
 static final Set<String> STOP=new HashSet<>(Arrays.asList("sprawdz pokaz podsumuj policz ile jaki jaka jakie odczytaj zweryfikuj mi prosze ten tego tej w z za na do dla o i oraz od po dane pliku projektu stan wynik ostatni ostatniego aktualny obecny".split(" ")));
 static final Pattern SUFFIX=Pattern.compile("(?:owego|owej|owych|owymi|owemu|owego|ami|ach|owie|owi|owym|owe|owy|owa|iem|ego|emu|ami|ach|owa|owa|ow|om|ie|ia|em|ym|a|u|y|e|i)$"),
 BLOCK=Pattern.compile("\\b(?:usun|usuw|skas|kasuj|zapis|nadpis|zmien|napraw|popraw|uruch|wyslij|wysyl|opublik|publik|zainstal|pobier|pobierz|przeni|wygener|generuj|wykon|github|internet|sieci|token|hasl|tajne|prywatn|sekret|udostep|przesl)\\w*");
 static String label(String kind){switch(kind){case "csv":return "statystyka CSV";case "json":return "klucze JSON";case "hash":return "suma SHA-256";case "glb":return "geometria GLB";default:return "";}}
 static final class Command {final String mode,query;final int index;Command(String m,String q,int i){mode=m;query=q;index=i;}}
 static Command request(String text){
  if(text==null||text.length()>400)return null;String t=text.trim(),f=NaturalChat.fold(t);
  Matcher m=Pattern.compile("(?iu)(?:znajdź|znajdz|pokaż|pokaz) podobny (?:zapamiętany |zapamietany )?odczyt\\s*:\\s*(.+)").matcher(t);
  if(m.matches())return new Command("search",m.group(1).trim(),0);
  if(Pattern.compile("^(?:znajdz|pokaz) podobny (?:zapamietany )?odczyt\\b").matcher(f).find())return new Command("bad",null,0);
  m=Pattern.compile("(?iu)wybierz (?:zapamiętany|zapamietany) odczyt\\s+([1-3])[.!?]?").matcher(t);
  if(m.matches())return new Command("select",null,Integer.parseInt(m.group(1)));
  if(f.startsWith("wybierz zapamietany odczyt"))return new Command("bad",null,0);
  return null;
 }
 static Set<String> tokens(String text){
  if(!IntentCorrections066.shape(text)||PersonalMemory.sensitive(text)||!ProjectReadPolicy.scrub(text).equals(text)||BLOCK.matcher(NaturalChat.fold(text)).find())return null;
  Set<String> result=new HashSet<>();Matcher matcher=Pattern.compile("[a-z0-9]+").matcher(NaturalChat.fold(text));
  while(matcher.find()){String w=matcher.group();if(STOP.contains(w)||w.length()<4)continue;String stem=SUFFIX.matcher(w).replaceFirst("");result.add(stem.length()>=4?stem:w);}
  return result.size()>=2?result:null;
 }
 static int[] similarity(String query,String phrase){
  Set<String> a=tokens(query),b=tokens(phrase);if(a==null||b==null)return null;
  Set<String> same=new HashSet<>(a),union=new HashSet<>(a);same.retainAll(b);union.addAll(b);
  return same.size()>=2&&same.equals(a)&&same.size()*3>=union.size()*2?new int[]{same.size()*100/union.size(),same.size()}:null;
 }
 static class Row {final String key,label,category;final int[] score;Row(String k,String l,String c,int[] s){key=k;label=l;category=c;score=s;}}
 static List<Row> candidates(String raw,String project,String query,IntentCorrections066.Exists exists)throws Exception{return candidates(raw,project,query,exists,3);}
 static List<Row> candidates(String raw,String project,String query,IntentCorrections066.Exists exists,int limit)throws Exception{
  List<Row> out=new ArrayList<>();if(!ExampleMemory059.SHA.matcher(project).matches()||tokens(query)==null)return out;
  JSONObject rows=IntentCorrections066.load(raw).optJSONObject(project);if(rows==null)return out;
  for(Iterator<String> keys=rows.keys();keys.hasNext();){String key=keys.next();JSONArray row=rows.getJSONArray(key);int[] score=similarity(query,row.getString(0));if(score==null)continue;
   try{if(!IntentCorrections066.phraseOk(row.getString(0)))continue;
    IntentCorrections066.Target t=IntentCorrections066.target(row.getString(1));
    if(!t.fingerprint.equals(row.getString(2))||!exists.check(t.path))continue;
    out.add(new Row(key,row.getString(0),label(t.plan.steps.get(0).kind),score));
   }catch(Exception ignored){}
  }
  out.sort((a,b)->{int x=Integer.compare(b.score[0],a.score[0]);if(x!=0)return x;x=Integer.compare(b.score[1],a.score[1]);return x!=0?x:a.key.compareTo(b.key);});
  return out.subList(0,Math.min(limit,out.size()));
 }
 static class Result {final String answer;final JSONObject anchor;Result(String a,JSONObject b){answer=a;anchor=b;}Result(String a){this(a,null);}}
 static Result search(String raw,String project,String query,IntentCorrections066.Exists exists)throws Exception{return search(raw,project,query,exists,"{}",CaptureTime053.now());}
 static Result search(String raw,String project,String query,IntentCorrections066.Exists exists,String feedbackRaw,long now)throws Exception{return search(raw,project,query,exists,feedbackRaw,now,"{}");}
 static Result search(String raw,String project,String query,IntentCorrections066.Exists exists,String feedbackRaw,long now,String healthRaw)throws Exception{
  List<Row> rows=candidates(raw,project,query,exists,12);if(rows.isEmpty())return new Result(BAD);
  String ctx=ReadFeedback067.context(tokens(query));JSONObject known=IntentCorrections066.load(raw).getJSONObject(project);Map<String,String> prefs=new HashMap<>();
  int healthOmitted=0;List<Row> healthy=new ArrayList<>();
  for(Row row:rows){if(IntentHealth067.blocked(healthRaw,project,known.getJSONArray(row.key)))healthOmitted++;else healthy.add(row);}
  rows=healthy;if(rows.isEmpty())return new Result(IntentHealth067.HELD);
  Map<String,List<String>> groups=ReadAdaptation068.groups(rows,known);Set<String> promoted=ReadAdaptation068.promotions(rows,known,project,ctx,feedbackRaw,now);
  int omitted=0;List<Row> kept=new ArrayList<>();
  for(Row row:rows){String pref=ReadFeedback067.preference(feedbackRaw,project,ctx,ReadFeedback067.definition(known.getJSONArray(row.key)),now);prefs.put(row.key,pref);if("reject".equals(pref))omitted++;else kept.add(row);}
  kept.sort((a,b)->{int x=Integer.compare(b.score[0],a.score[0]);if(x!=0)return x;x=Integer.compare(b.score[1],a.score[1]);return x!=0?x:Boolean.compare(!promoted.contains(a.key),!promoted.contains(b.key));});
  kept.sort((a,b)->Boolean.compare(!"accept".equals(prefs.get(a.key)),!"accept".equals(prefs.get(b.key))));
  rows=kept.subList(0,Math.min(3,kept.size()));
  if(rows.isEmpty())return new Result("W tym samym kontekście wcześniej odrzuciłeś wszystkie pasujące propozycje. Napisz „Usuń wybory zapamiętanych odczytów”, aby ponownie je rozważyć.");
  StringBuilder out=new StringBuilder("Podobne zapamiętane odczyty tego projektu. To propozycje na podstawie wspólnych słów, nie pewność intencji.");
  JSONArray keys=new JSONArray();JSONObject adaptive=new JSONObject();int i=0;
  for(Row row:rows){keys.put(row.key);out.append("\n").append(++i).append(". ").append(row.label).append(" (").append(row.category).append(")");if("accept".equals(prefs.get(row.key)))out.append(" — Twój wcześniej potwierdzony wybór");else if(promoted.contains(row.key))out.append(" — sugeruję na podstawie podobnych, wcześniej potwierdzonych wyborów");if(groups.containsKey(row.key))adaptive.put(row.key,new JSONArray(groups.get(row.key)));}
  if(healthOmitted>0)out.append("\nPominąłem ").append(healthOmitted).append(" odczytów niepotwierdzonych w ostatnim audycie tej definicji.");
  if(omitted>0)out.append("\nPominąłem ").append(omitted).append(" propozycji wcześniej przez Ciebie odrzuconych dla tego samego zestawu słów.");
  out.append("\nNapisz „Wybierz zapamiętany odczyt 1” (lub numer innej propozycji). Dopiero wtedy pokażę polecenie; nie wykonuję odczytu.");
  return new Result(out.toString(),new JSONObject().put("kind","local_chat_history").put("scope","intent_candidates066").put("project",project).put("version",ExampleMemory059.digest(raw)).put("keys",keys).put("context",ctx).put("adaptive_members068",adaptive).put("feedback_version",ExampleMemory059.digest(feedbackRaw)).put("health_version",ExampleMemory059.digest(healthRaw)));
 }
 static Result select(String raw,String project,int number,JSONObject anchor,IntentCorrections066.Exists exists)throws Exception{return select(raw,project,number,anchor,exists,"{}");}
 static Result select(String raw,String project,int number,JSONObject anchor,IntentCorrections066.Exists exists,String healthRaw)throws Exception{
  if(anchor==null||!anchor.optString("kind").equals("local_chat_history")||!anchor.optString("scope").equals("intent_candidates066")||!anchor.optString("project").equals(project)||!anchor.optString("version").equals(ExampleMemory059.digest(raw)))return new Result(STALE);
  JSONArray keys=anchor.optJSONArray("keys");if(keys==null||keys.length()<1||keys.length()>3||number<1||number>keys.length()||!(keys.opt(number-1) instanceof String))return new Result(STALE);
  JSONObject rows=IntentCorrections066.load(raw).optJSONObject(project);JSONArray row=rows==null?null:rows.optJSONArray(keys.getString(number-1));
  if(row==null||!IntentCorrections066.phraseOk(row.getString(0)))return new Result(STALE);
  if(IntentHealth067.blocked(healthRaw,project,row))return new Result(IntentHealth067.HELD);
  try{IntentCorrections066.Target t=IntentCorrections066.target(row.getString(1));if(!t.fingerprint.equals(row.getString(2))||!exists.check(t.path))return new Result(STALE);}catch(Exception e){return new Result(STALE);}
  return new Result("Wybrany zapamiętany odczyt: "+row.getString(0)+"\nZalecane polecenie:\n"+row.getString(1)+"\nPotwierdziłem parser i dostępność pliku; jeszcze go nie odczytuję. Wyślij to polecenie samodzielnie.");
 }
 static Result apply(String raw,String project,Command c,JSONObject before,IntentCorrections066.Exists exists)throws Exception{return apply(raw,project,c,before,exists,"{}",CaptureTime053.now());}
 static Result apply(String raw,String project,Command c,JSONObject before,IntentCorrections066.Exists exists,String feedbackRaw,long now)throws Exception{return apply(raw,project,c,before,exists,feedbackRaw,now,"{}");}
 static Result apply(String raw,String project,Command c,JSONObject before,IntentCorrections066.Exists exists,String feedbackRaw,long now,String healthRaw)throws Exception{
  if(c.mode.equals("search"))return search(raw,project,c.query,exists,feedbackRaw,now,healthRaw);
  if(c.mode.equals("select")){
   if(before!=null&&before.has("feedback_version")&&!before.optString("feedback_version").equals(ExampleMemory059.digest(feedbackRaw)))return new Result(STALE);
   if(before!=null&&before.has("health_version")&&!before.optString("health_version").equals(ExampleMemory059.digest(healthRaw)))return new Result(STALE);
   Result result=select(raw,project,c.index,before,exists,healthRaw);
   if(!result.answer.equals(STALE)&&!result.answer.equals(IntentHealth067.HELD)&&before!=null&&ReadFeedback067.sha(before.opt("context"))){
    String key=before.getJSONArray("keys").getString(c.index-1);JSONArray row=IntentCorrections066.load(raw).getJSONObject(project).getJSONArray(key);
    JSONObject chosen=new JSONObject().put("kind","local_chat_history").put("scope","intent_selected067").put("project",project).put("version",ExampleMemory059.digest(raw)).put("context",before.getString("context")).put("key",key).put("definition",ReadFeedback067.definition(row));
    JSONObject members=before.optJSONObject("adaptive_members068");if(members!=null){String cluster=ReadAdaptation068.validateMembers(members.optJSONArray(key),IntentCorrections066.load(raw).getJSONObject(project),key,exists,healthRaw,project);if(cluster!=null)chosen.put("adaptive_cluster068",cluster);}
    return new Result(result.answer+"\nJeśli to zły wybór, napisz „Odrzuć tę zapamiętaną propozycję”. Po wykonaniu odczytu możesz napisać „Ten zapamiętany odczyt był trafny”.",chosen);
   }return result;
  }return new Result(BAD);
 }
}
