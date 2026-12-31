package pl.localagent.ai;
import java.io.*;
import java.util.*;
import java.util.regex.*;
import java.text.Normalizer;
import org.json.*;
/** Exact project-local user correction; reuse recommends only, no execution. */
final class IntentCorrections066 {
 static final String KEY="intent_corrections066",
 BAD="Nie zapisałem poprawki intencji. Podaj krótką niejednoznaczną frazę odczytu i jedno istniejące lokalne polecenie CSV, JSON, SHA-256 lub GLB. Niczego nie uruchamiam przez model ani sieć.",
 TRANSFER_BAD="Nie przeniosłem sprawdzonego odczytu. Wskaż dokładny zapamiętany skrót i inny plik tego samego typu w tym projekcie. Oba odczyty muszą być kompletne; nie przenoszę oczekiwanych sum SHA-256.",
 LAST_BAD="Nie zapamiętałem ostatniego odczytu. Bezpośrednio wcześniej musi być kompletny odczyt CSV, JSON, SHA-256 lub GLB w tym samym projekcie; jego bieżący wynik musi się zgadzać.",
 MISSING="Nie mam tej poprawki intencji w wybranym projekcie.",
 STALE="Poprawka intencji nie jest już potwierdzona: plik jest niedostępny albo zmieniło się rozpoznanie polecenia. Nie uruchamiam odczytu. Zastąp lub usuń poprawkę.";
 static final int LIMIT=100000;
 static final Set<String> KINDS=new HashSet<>(Arrays.asList("csv","json","hash","glb"));
 static String clean(String text){return Normalizer.normalize(text.trim(),Normalizer.Form.NFC).replaceAll("\\s+"," ").replaceAll("[ .!?]+$","");}
 static String key(String text){return clean(text).toLowerCase(Locale.ROOT);}
 static boolean shape(String text){
  if(text==null||text.length()>120||text.matches("(?s).*[\\x00-\\x1f\\x7f].*"))return false;
  String s=clean(text),f=NaturalChat.fold(s);int count=s.split(" ").length;
  return s.matches("[A-Za-zĄĆĘŁŃÓŚŹŻąćęłńóśźż0-9][A-Za-zĄĆĘŁŃÓŚŹŻąćęłńóśźż0-9 -]{3,99}")&&count>=2&&count<=10
  &&f.matches("^(?:sprawdz|pokaz|podsumuj|policz|ile|jaki|jaka|jakie|odczytaj|zweryfikuj) .*")
  &&!Pattern.compile("\\b(?:usun|skasuj|zapisz|nadpisz|zmien|napraw|popraw|uruchom|wyslij|opublikuj|zainstaluj|pobierz|przenies|wygeneruj|wykonaj|github|internet|token|haslo)\\b").matcher(f).find()
  &&!PersonalMemory.sensitive(s)&&ProjectReadPolicy.scrub(s).equals(s);
 }
 static boolean phraseOk(String text){
  if(!shape(text)||!IntentAudit066.route(text).kind.equals("F"))return false;
  if(ProjectVocabulary065.request(text)!=null||ProjectRoutines065.request(text)!=null||LearningAudit068.request(text)!=null||ToolCatalog058.request(text)!=null||ToolSelfcheck065.request(text)
   ||ModelEvaluation065.request(text)!=null||IntentBenchmark066.request(text)!=null||ArtifactIntent065.request(text)!=null||ProjectRegression059.request(text)
   ||PersonalMemory.command(text)!=null||IntentHealth067.request(text)!=null)return false;
  return ReadonlyBatch065.plan(Collections.singletonList(text)).steps==null;
 }
 static final class Command {final String mode,phrase,target,expected;Command(String m,String p,String t){this(m,p,t,null);}Command(String m,String p,String t,String e){mode=m;phrase=p;target=t;expected=e;}}
 static Command request(String text){
  if(text==null||text.length()>450)return null;String t=text.trim();
  Matcher transfer=Pattern.compile("(?iu)zaproponuj odczyt\\s+(.+?)\\s+dla pliku\\s+(.+)").matcher(t);
  if(transfer.matches())return new Command("transfer",clean(transfer.group(1)),transfer.group(2).trim());
  if(NaturalChat.fold(t).startsWith("zaproponuj odczyt"))return new Command("bad",null,null);
  Matcher last=Pattern.compile("(?iu)zapami[ęe]taj ten odczyt jako\\s*:\\s*(.+)").matcher(t);
  if(last.matches())return new Command("last",clean(last.group(1)),null);
  if(NaturalChat.fold(t).startsWith("zapamietaj ten odczyt jako"))return new Command("bad",null,null);
  Matcher m=Pattern.compile("(?iu)(?:naucz si[ęe]|zapisz|zastąp|zastap) poprawk[ęei] intencji\\s*:\\s*(.*?)\\s*=>\\s*(.+)").matcher(t);
  if(m.matches())return new Command(NaturalChat.fold(t).startsWith("zastap")?"replace":"save",clean(m.group(1)),m.group(2).trim());
  if(Pattern.compile("(?iu)^(?:naucz si[ęe]|zapisz|zastąp|zastap) poprawk[ęei] intencji\\b").matcher(t).find())return new Command("bad",null,null);
  m=Pattern.compile("(?iu)(?:usuń|usun) poprawk[ęei] intencji\\s*:\\s*(.+)").matcher(t);
  if(m.matches())return new Command("drop",clean(m.group(1)),null);
  if(Arrays.asList("pokaz poprawki intencji","pokaz zapamietane poprawki intencji").contains(NaturalChat.fold(t).replaceAll("[ .!?]+$","")))return new Command("list",null,null);
  return null;
 }
 static void need(boolean b)throws IOException{if(!b)throw new IOException(BAD);}
 static JSONObject load(String raw)throws Exception{
  need(raw!=null&&raw.length()<=LIMIT);JSONObject d=new JSONObject(raw);need(d.toString().equals(raw)&&d.length()<=8);
  for(Iterator<String> it=d.keys();it.hasNext();){String p=it.next();JSONObject rows=d.getJSONObject(p);need(ExampleMemory059.SHA.matcher(p).matches()&&rows.length()<=12);
   for(Iterator<String> keys=rows.keys();keys.hasNext();){String k=keys.next();JSONArray r=rows.getJSONArray(k);
    need(r.length()==3&&r.get(0) instanceof String&&r.get(1) instanceof String&&r.get(2) instanceof String&&shape(r.getString(0))
    &&k.equals(key(r.getString(0)))&&!r.getString(1).isEmpty()&&r.getString(1).length()<=200&&!PersonalMemory.sensitive(r.getString(1))
    &&ProjectReadPolicy.scrub(r.getString(1)).equals(r.getString(1))&&ExampleMemory059.SHA.matcher(r.getString(2)).matches());
   }
  }return d;
 }
 static final class Target {final ReadonlyBatch065.Plan plan;final String fingerprint,path;Target(ReadonlyBatch065.Plan p,String f,String s){plan=p;fingerprint=f;path=s;}}
 static Target target(String t)throws Exception{
  need(t!=null&&!t.isEmpty()&&t.length()<=200&&t.equals(t.trim())&&!t.contains(";")&&!t.matches("(?s).*[\\x00-\\x1f\\x7f].*")&&!PersonalMemory.sensitive(t)&&ProjectReadPolicy.scrub(t).equals(t));
  ReadonlyBatch065.Plan plan=ReadonlyBatch065.plan(Collections.singletonList(t));need(plan.error==null&&plan.steps!=null&&plan.steps.size()==1);
  ReadonlyBatch065.Step step=plan.steps.get(0);need(KINDS.contains(step.kind)&&step.args.length>=1);
  String path=step.args[0];need(ProjectRoutines065.safePath(path)&&path.split("/",-1).length<=8);
  String fingerprint=ExampleMemory059.digest(new JSONArray().put(step.kind).put(new JSONArray(Arrays.asList(step.args))).toString());
  return new Target(plan,fingerprint,path);
 }
 interface Exists{boolean check(String path)throws Exception;}
 static final class Result {final String answer,updated;Result(String a,String u){answer=a;updated=u;}Result(String a){this(a,null);}}
 static String suffix(String name){int slash=name.lastIndexOf('/'),dot=name.lastIndexOf('.');return dot>slash+1?name.substring(dot).toLowerCase(Locale.ROOT):"";}
 static final class Transfer {final String command;final Target source,dest;Transfer(String c,Target s,Target d){command=c;source=s;dest=d;}}
 static Transfer transferCommand(JSONArray old,String path)throws Exception{
  need(path!=null&&path.matches("[A-Za-z0-9_./-]{1,160}")&&ProjectRoutines065.safePath(path)&&path.split("/",-1).length<=8&&!PersonalMemory.sensitive(path)&&ProjectReadPolicy.scrub(path).equals(path));
  Target source=target(old.getString(1));need(source.fingerprint.equals(old.getString(2))&&!source.path.equals(path));
  ReadonlyBatch065.Step step=source.plan.steps.get(0);String c;
  switch(step.kind){
   case "hash":need(step.args.length==2&&step.args[1]==null&&suffix(source.path).equals(suffix(path)));c="Oblicz SHA-256 pliku "+path;break;
   case "csv":c="Podsumuj kolumnę "+step.args[1]+" w pliku "+path;break;
   case "json":c="Sprawdź duplikaty kluczy w pliku "+path;break;
   case "glb":c="Sprawdź wymiary siatek GLB w pliku "+path;break;
   default:throw new IOException(TRANSFER_BAD);
  }
  Target dest=target(c);ReadonlyBatch065.Step next=dest.plan.steps.get(0);
  need(dest.path.equals(path)&&next.kind.equals(step.kind)&&Arrays.equals(Arrays.copyOfRange(step.args,1,step.args.length),Arrays.copyOfRange(next.args,1,next.args.length)));
  return new Transfer(c,source,dest);
 }
 static Result transfer(JSONArray old,String path,ReadonlyBatch065.Reader reader,Exists exists)throws Exception{
  if(old==null)return new Result(MISSING);
  try{
   Transfer t=transferCommand(old,path);
   if(!exists.check(t.source.path)||!exists.check(t.dest.path))return new Result(TRANSFER_BAD);
   for(Target target:Arrays.asList(t.source,t.dest)){
    List<RoutineBaseline065.Observation> observed=RoutineBaseline065.observe(target.plan,reader);
    if(observed.size()!=1||observed.get(0).sha==null)return new Result(TRANSFER_BAD);
   }
   if(!exists.check(t.source.path)||!exists.check(t.dest.path)||!transferCommand(old,path).command.equals(t.command))return new Result(STALE);
   return new Result("Przeniosłem sprawdzony sposób odczytu na "+path+". Potwierdziłem kompletne lokalne odczyty obu plików; nie kopiuję wartości ani nie zmieniam pamięci. Zalecane polecenie:\n"+t.command+"\nWyślij je, jeśli chcesz zobaczyć bieżący wynik. Nie wykonuję go automatycznie po tej sugestii.");
  }catch(Exception e){return new Result(TRANSFER_BAD);}
 }
 static Command resolveLast(Command c,JSONArray history,JSONObject anchor,String project){
  if(!c.mode.equals("last"))return c;
  if(anchor==null||!anchor.optString("kind").equals("project_read")||project==null||!project.equals(anchor.optString("project"))||history.length()<2)return c;
  JSONObject before=history.optJSONObject(history.length()-2),after=history.optJSONObject(history.length()-1);
  if(before==null||after==null||!before.optString("role").equals("user")||!after.optString("role").equals("assistant")||before.optBoolean("context_reset")||after.optBoolean("context_reset"))return c;
  try{String command=before.optString("content"),result=after.optString("content");
   Target t=target(command);if(!RoutineBaseline065.validResult(t.plan.steps.get(0).kind,result))return c;
   return new Command("last",c.phrase,command,result);
  }catch(Exception e){return c;}
 }
 static Result apply(String raw,String project,Command c,ReadonlyBatch065.Reader reader,Exists exists)throws Exception{
  need(ExampleMemory059.SHA.matcher(project).matches());JSONObject d=load(raw),rows=d.optJSONObject(project);if(rows==null)rows=new JSONObject();
  if(c.mode.equals("last")&&(c.expected==null||c.target==null))return new Result(LAST_BAD);
  if(c.mode.equals("list")){
   if(rows.length()==0)return new Result("Nie mam zapisanych poprawek intencji w tym projekcie.");
   List<String> keys=new ArrayList<>();rows.keys().forEachRemaining(keys::add);Collections.sort(keys);
   StringBuilder out=new StringBuilder("Poprawki intencji tego projektu (tylko zalecenia odczytu):");
   for(String k:keys){JSONArray r=rows.getJSONArray(k);out.append("\n• ").append(r.getString(0)).append(" → ").append(r.getString(1));}
   return new Result(out.append("\nAby usunąć, napisz „Usuń poprawkę intencji: [fraza]”. Nie uruchamiam zapisanych poleceń.").toString());
  }
  need(!c.mode.equals("bad")&&shape(c.phrase));String k=key(c.phrase);JSONArray old=rows.optJSONArray(k);String answer;
  if(c.mode.equals("transfer")){if(!phraseOk(c.phrase))return new Result(TRANSFER_BAD);return transfer(old,c.target,reader,exists);}
  if(c.mode.equals("drop")){
   if(old==null)return new Result(MISSING);rows.remove(k);if(rows.length()==0)d.remove(project);answer="Usunąłem poprawkę intencji. Pliki bez zmian.";
  }else{
   need(Arrays.asList("save","replace","last").contains(c.mode)&&phraseOk(c.phrase));
   if(old!=null&&Arrays.asList("save","last").contains(c.mode))return new Result("Taka poprawka już istnieje. Użyj „Zastąp poprawkę intencji: [fraza] => [polecenie]”.");
   if(old==null&&c.mode.equals("replace"))return new Result(MISSING);
   if(old==null&&(rows.length()>=12||!d.has(project)&&d.length()>=8))return new Result("Pamięć poprawek intencji jest pełna. Usuń niepotrzebną poprawkę.");
   Target t=target(c.target);need(exists.check(t.path));
   List<RoutineBaseline065.Observation> observed=RoutineBaseline065.observe(t.plan,reader);if(observed.size()!=1||observed.get(0).sha==null){if(c.mode.equals("last"))return new Result(LAST_BAD);throw new IOException(BAD);}
   if(c.mode.equals("last")&&!c.expected.equals(observed.get(0).result))return new Result(LAST_BAD);
   if(!exists.check(t.path)||!target(c.target).fingerprint.equals(t.fingerprint))return new Result(STALE);
   rows.put(k,new JSONArray().put(c.phrase).put(c.target).put(t.fingerprint));d.put(project,rows);
   answer=(c.mode.equals("last")?"Zapamiętałem skrót ostatniego odczytu. Potwierdziłem ten sam wynik w bieżącym projekcie. ":"")+"Zapamiętałem poprawkę intencji dla tego projektu. Sprawdziłem jedno lokalne polecenie odczytu na istniejącym pliku, nie zapisuję wyniku. Gdy ponownie wpiszesz tę samą frazę, zaproponuję polecenie, nie uruchomię go automatycznie.";
  }
  String updated=d.toString();load(updated);return new Result(answer,updated);
 }
 static boolean has(String raw,String project,String text){
  try{if(!shape(text))return false;JSONObject rows=load(raw).optJSONObject(project);return rows!=null&&rows.has(key(text))&&phraseOk(text);}catch(Exception e){return false;}
 }
 static String lookup(String raw,String project,String text,Exists exists)throws Exception{return lookup(raw,project,text,exists,"{}");}
 static String lookup(String raw,String project,String text,Exists exists,String healthRaw)throws Exception{
  JSONObject rows=load(raw).optJSONObject(project);JSONArray old=rows==null?null:rows.optJSONArray(key(text));
  if(old==null||!phraseOk(text))return null;
  try{if(IntentHealth067.blocked(healthRaw,project,old))return IntentHealth067.HELD;}catch(Exception e){return IntentHealth067.BAD;}
  try{
   Target t=target(old.getString(1));if(!t.fingerprint.equals(old.getString(2))||!exists.check(t.path))return STALE;
  }catch(Exception e){return STALE;}
  return "Rozpoznałem Twoją wcześniejszą poprawkę intencji w tym projekcie. Ponownie potwierdziłem rozpoznanie polecenia i dostępność pliku. Zalecany odczyt:\n"+old.getString(1)+"\nMożesz wysłać to dokładne polecenie. Jeszcze nie odczytuję zawartości ani nie zmieniam pliku.";
 }
}
