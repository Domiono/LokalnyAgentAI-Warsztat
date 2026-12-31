package pl.localagent.ai;
import java.io.*;
import java.util.*;
import java.util.regex.*;
import org.json.*;

/** Explicitly named local read-only routine with typed, revalidated bounded steps. */
final class ProjectRoutines065 {
 static final String KEY="project_routines065";
 static final String BAD="Nie zapisałem ani nie wykonałem rutyny. Wybierz 2–6 obsługiwanych lokalnych odczytów, w tym co najmniej jeden plik projektu. Oddziel kroki średnikami; np. „Zapisz rutynę Przegląd: Podsumuj kolumnę Cena w pliku dane.csv; Sprawdź duplikaty kluczy w pliku config.json”.";
 static final String MISSING="Nie mam rutyny o tej nazwie w wybranym projekcie.";
 static final String STALE="Projekt lub zapisane kroki zmieniły się podczas odczytu. Nie kontynuuję.";
 static final String NAME="[A-Za-zĄĆĘŁŃÓŚŹŻąćęłńóśźż0-9][A-Za-zĄĆĘŁŃÓŚŹŻąćęłńóśźż0-9 _-]{0,39}";
 static final Pattern SAVE=Pattern.compile("(?isu)(zapisz|zapamiętaj|zapamietaj|zastąp|zastap)\\s+rutyn[ęe]\\s+(.{1,40}?)\\s*:\\s*(.+)");
 static final Pattern OTHER=Pattern.compile("(?iu)(uruchom|wykonaj|pokaż|pokaz|usuń|usun)\\s+rutyn[ęe]\\s+(.{1,40}?)[?!]?");
 static final class Command {final String mode,name;final List<String> rows;Command(String m,String n,List<String> r){mode=m;name=n;rows=r;}}
 static String name(String raw){return raw.trim().replaceAll("\\s+"," ");}
 static boolean valid(String name){return name!=null&&name.matches(NAME)&&name.equals(name(name))&&!PersonalMemory.sensitive(name)&&ProjectReadPolicy.scrub(name).equals(name);}
 static Command request(String text){
  if(text==null||text.length()>1500)return null;String t=text.trim();Matcher m=SAVE.matcher(t);
  if(m.matches())return new Command(NaturalChat.fold(m.group(1)).equals("zastap")?"replace":"save",name(m.group(2)),ReadonlyBatch065.request("Wykonaj po kolei: "+m.group(3)));
  if(Arrays.asList("pokaz rutyny projektu","jakie rutyny pamietasz","lista rutyn projektu").contains(NaturalChat.fold(t).replaceAll("\\s+"," ").replaceAll("[ .!?]+$","")))return new Command("list",null,null);
  m=OTHER.matcher(t.replaceAll("[.]+$",""));if(!m.matches())return null;
  String verb=NaturalChat.fold(m.group(1));
  return new Command(verb.equals("pokaz")?"show":verb.equals("usun")?"drop":"run",name(m.group(2)),null);
 }
 static void need(boolean b)throws IOException{if(!b)throw new IOException(BAD);}
 static boolean safePath(String path){
  if(path==null||!path.matches("[A-Za-z0-9_./ -]{1,160}"))return false;
  for(String p:path.split("/",-1)){
   String l=p.toLowerCase(Locale.ROOT);
   if(p.isEmpty()||p.startsWith(".")||Arrays.asList("node_modules","venv","__pycache__").contains(l)
    ||Arrays.asList("secret","credential","password","token","private_key").stream().anyMatch(l::contains))return false;
  }return true;
 }
 static ReadonlyBatch065.Plan checkPlan(List<String> rows)throws Exception{
  need(rows!=null&&rows.size()>=2&&rows.size()<=6);int total=0;
  for(String row:rows){need(row!=null&&row.length()>=1&&row.length()<=240&&row.equals(row.trim())&&!row.contains("@")&&!row.matches("(?s).*[\\x00-\\x1f\\x7f].*"));total+=row.length();}
  need(total<=1400);ReadonlyBatch065.Plan p=ReadonlyBatch065.plan(rows);need(p.error==null&&p.steps!=null);
  boolean file=false;for(ReadonlyBatch065.Step s:p.steps){
   if(s.kind.equals("everyday"))continue;
   need(Arrays.asList("csv","json","hash","glb").contains(s.kind)&&safePath(s.args[0]));file=true;
  }need(file);return p;
 }
 static JSONArray kinds(ReadonlyBatch065.Plan p){JSONArray d=new JSONArray();for(ReadonlyBatch065.Step s:p.steps)d.put(s.kind);return d;}
 static List<String> strings(JSONArray rows)throws Exception{
  List<String> out=new ArrayList<>();need(rows.length()<=6);
  for(int i=0;i<rows.length();i++){need(rows.get(i) instanceof String);out.add(rows.getString(i));}return out;
 }
 static JSONObject load(String raw)throws Exception{
  need(raw!=null&&raw.length()<=100000);JSONObject d=new JSONObject(raw);need(d.length()<=8&&d.toString().equals(raw));
  for(Iterator<String> k=d.keys();k.hasNext();){
   String project=k.next();need(project.matches("[a-f0-9]{64}"));JSONObject routines=d.getJSONObject(project);need(routines.length()<=6);
   for(Iterator<String> names=routines.keys();names.hasNext();){
    String label=names.next();JSONArray row=routines.getJSONArray(label);
    need(row.length()==3&&row.get(0) instanceof String&&valid(row.getString(0))&&NaturalChat.fold(row.getString(0)).equals(label));
    ReadonlyBatch065.Plan p=checkPlan(strings(row.getJSONArray(1)));need(kinds(p).toString().equals(row.getJSONArray(2).toString()));
   }
  }return d;
 }
 static final class Result {final String answer,updated;final ReadonlyBatch065.Plan plan;Result(String a,String u,ReadonlyBatch065.Plan p){answer=a;updated=u;plan=p;}Result(String a){this(a,null,null);}}
 static Result apply(String raw,String project,Command c)throws Exception{
  JSONObject d=load(raw);need(project.matches("[a-f0-9]{64}"));JSONObject routines=d.optJSONObject(project);if(routines==null)routines=new JSONObject();
  if(c.mode.equals("list")){
   List<String> keys=new ArrayList<>();for(Iterator<String> it=routines.keys();it.hasNext();)keys.add(it.next());Collections.sort(keys);
   StringBuilder b=new StringBuilder("Rutyny wybranego projektu: "+routines.length());
   for(String k:keys){JSONArray row=routines.getJSONArray(k);b.append("\n• ").append(row.getString(0)).append(" — ").append(row.getJSONArray(1).length()).append(" kroków");}
   return new Result(b.append("\nNie uruchamiam ich w tle. Napisz „Uruchom rutynę [nazwa]”.").toString());
  }
  need(valid(c.name));String label=NaturalChat.fold(c.name),answer;JSONArray old=routines.optJSONArray(label);
  if(c.mode.equals("save")||c.mode.equals("replace")){
   if(old!=null&&c.mode.equals("save"))return new Result("Taka rutyna już istnieje. Użyj „Zastąp rutynę "+old.getString(0)+": …”.");
   if(old==null&&c.mode.equals("replace"))return new Result(MISSING);
   ReadonlyBatch065.Plan plan=checkPlan(c.rows);
   if(old==null)need(routines.length()<6&&(d.has(project)||d.length()<8));
   routines.put(label,new JSONArray().put(c.name).put(new JSONArray(c.rows)).put(kinds(plan)));d.put(project,routines);
   answer="Zapisałem rutynę "+c.name+": "+c.rows.size()+" zatwierdzonych lokalnych odczytów. Nie uruchomiłem jej.";
  }else{
   if(old==null)return new Result(MISSING);
   if(c.mode.equals("run"))return new Result(old.getString(0),null,checkPlan(strings(old.getJSONArray(1))));
   if(c.mode.equals("show")){
    StringBuilder b=new StringBuilder("Rutyna "+old.getString(0)+":");
    List<String> steps=strings(old.getJSONArray(1));for(int i=0;i<steps.size();i++)b.append("\n").append(i+1).append(". ").append(steps.get(i));
    return new Result(b.append("\nJeszcze nie uruchamiam.").toString());
   }
   need(c.mode.equals("drop"));routines.remove(label);if(routines.length()==0)d.remove(project);else d.put(project,routines);
   answer="Usunąłem rutynę "+old.getString(0)+". Pliki bez zmian.";
  }
  String updated=d.toString();load(updated);return new Result(answer,updated,null);
 }
}
