package pl.localagent.ai;
import java.io.*;
import java.util.*;
import java.util.regex.*;
import org.json.*;

/** Hashes successful derived local file output, never the source or old values. */
final class RoutineBaseline065 {
 static final String KEY="routine_baselines065",BAD="Nie potwierdziłem punktu odniesienia rutyny. Użyj zapisanej rutyny z kompletnymi wynikami lokalnych odczytów.",
  MISSING="Nie ma punktu odniesienia dla tej rutyny w wybranym projekcie. Najpierw zapisz punkt odniesienia rutyny.",
  STALE="Definicja rutyny zmieniła się. Zapisz jej nowy punkt odniesienia, nie porównuję różnych zestawów.",
  COMPLETE_FAIL="Nie zapisałem punktu odniesienia: co najmniej jeden lokalny odczyt jest niepełny lub niepotwierdzony. Poprzedni punkt bez zmian.";
 static final String PREFIX="Wyniki planu lokalnych odczytów:\n1. ",
  SUFFIX="\nKażdy krok ma osobny wynik. Nie uruchamiam kodu ani sieci i nie zmieniam plików.";
 static final Map<String,String> LABELS=new HashMap<>();
 static {LABELS.put("csv","statystyki CSV");LABELS.put("json","klucze JSON");LABELS.put("hash","SHA-256");LABELS.put("glb","geometria GLB");}
 static String[] request(String text){
  if(text==null||text.length()>150)return null;String t=text.trim().replaceAll("[.!?]+$","");
  Matcher m=Pattern.compile("(?iu)(zapisz|zastąp|zastap|usuń|usun) punkt odniesienia rutyny (.{1,40})").matcher(t);
  if(m.matches())return new String[]{NaturalChat.fold(m.group(1)).equals("usun")?"drop":"save",ProjectRoutines065.name(m.group(2))};
  m=Pattern.compile("(?iu)(?:porównaj rutynę|porownaj rutyne) (.{1,40}) z punktem odniesienia").matcher(t);
  return m.matches()?new String[]{"compare",ProjectRoutines065.name(m.group(1))}:null;
 }
 static void need(boolean b)throws IOException{if(!b)throw new IOException(BAD);}
 static JSONObject load(String raw)throws Exception{
  need(raw!=null&&raw.length()<=100000);JSONObject d=new JSONObject(raw);need(d.length()<=48&&d.toString().equals(raw));
  for(Iterator<String> keys=d.keys();keys.hasNext();){
   String k=keys.next();JSONArray row=d.getJSONArray(k);
   need(k.matches("[a-f0-9]{64}")&&row.length()==2&&row.get(0) instanceof String&&row.getString(0).matches("[a-f0-9]{64}"));
   JSONArray steps=row.getJSONArray(1);need(steps.length()>=1&&steps.length()<=6);int last=0;
   for(int i=0;i<steps.length();i++){
    JSONArray s=steps.getJSONArray(i);
    need(s.length()==3&&s.get(0) instanceof Integer&&s.getInt(0)>last&&s.getInt(0)<=6&&s.get(1) instanceof String&&LABELS.containsKey(s.getString(1))
         &&s.get(2) instanceof String&&s.getString(2).matches("[a-f0-9]{64}"));last=s.getInt(0);
   }
  }return d;
 }
 static boolean validResult(String kind,String answer){
  if(answer==null||answer.length()>1000||answer.equals(ReadonlyBatch065.FAIL))return false;
  if(kind.equals("csv")){
   Matcher m=Pattern.compile("^Kolumna .+?: liczby ([0-9]+), puste 0, nieliczbowe 0, niezgodna liczba kolumn 0[.]\\nSuma: ").matcher(answer);
   return m.find()&&Integer.parseInt(m.group(1))>0;
  }
  if(kind.equals("json"))return Pattern.compile("^[^\\n]+: Powtórzone klucze w tych samych obiektach JSON: [0-9]+[.]").matcher(answer).find();
  if(kind.equals("hash"))return Pattern.compile("^SHA-256 \\([0-9]+ B\\): [a-f0-9]{64}(?:\\n|$)").matcher(answer).find();
  if(kind.equals("glb")){
   Matcher m=Pattern.compile("^GLB: potwierdzone wymiary prymitywów ([0-9]+), niepotwierdzone 0, rozbieżne lub brak deklaracji min/max [0-9]+[.]").matcher(answer);
   return m.find()&&Integer.parseInt(m.group(1))>0;
  }return false;
 }
 static final class Observation {final int index;final String kind,sha,result;Observation(int i,String k,String s,String r){index=i;kind=k;sha=s;result=r;}}
 static List<Observation> observe(ReadonlyBatch065.Plan prepared,ReadonlyBatch065.Reader reader)throws Exception{
  List<Observation> out=new ArrayList<>();int i=0;
  for(ReadonlyBatch065.Step step:prepared.steps){
   ++i;if(step.kind.equals("everyday"))continue;
   ReadonlyBatch065.Result ran=ReadonlyBatch065.execute(new ReadonlyBatch065.Plan(Collections.singletonList(step),null),reader);
   String output=ran.answer,result=ran.project&&output.startsWith(PREFIX)&&output.endsWith(SUFFIX)?output.substring(PREFIX.length(),output.length()-SUFFIX.length()):null;
   out.add(new Observation(i,step.kind,validResult(step.kind,result)?ExampleMemory059.digest(result):null,result));
  }return out;
 }
 static final class Result {final String answer,updated,key,version;final ReadonlyBatch065.Plan plan;Result(String a,String u,String k,String v,ReadonlyBatch065.Plan p){answer=a;updated=u;key=k;version=v;plan=p;}Result(String a,String u){this(a,u,null,null,null);}Result(String a){this(a,null);}}
 static Result prepare(String raw,String routineRaw,String project,String mode,String name)throws Exception{
  need(ProjectRoutines065.valid(name)&&project.matches("[a-f0-9]{64}"));
  JSONObject d=load(raw);String k=ExampleMemory059.digest(project+"\n"+NaturalChat.fold(name));JSONArray old=d.optJSONArray(k);
  if(mode.equals("drop")){
   if(old==null)return new Result(MISSING);
   d.remove(k);return new Result("Usunąłem punkt odniesienia rutyny. Pliki bez zmian.",d.toString());
  }
  JSONObject p=ProjectRoutines065.load(routineRaw).optJSONObject(project);
  JSONArray row=p==null?null:p.optJSONArray(NaturalChat.fold(name));
  if(row==null)return new Result(ProjectRoutines065.MISSING);
  String version=ExampleMemory059.digest(row.toString());
  if(mode.equals("compare")){
   if(old==null)return new Result(MISSING);
   if(!old.getString(0).equals(version))return new Result(STALE);
  }else need(mode.equals("save"));
  if(old==null&&d.length()>=48)return new Result("Pamięć punktów odniesienia jest pełna (48). Usuń zbędny punkt.");
  return new Result(row.getString(0),null,k,version,ProjectRoutines065.checkPlan(ProjectRoutines065.strings(row.getJSONArray(1))));
 }
 static Result finish(String raw,Result prep,String mode,List<Observation> observations)throws Exception{
  JSONObject d=load(raw);
  if(mode.equals("save")){
   if(observations.isEmpty())return new Result(COMPLETE_FAIL);
   JSONArray steps=new JSONArray();
   for(Observation x:observations){
    if(x.sha==null)return new Result(COMPLETE_FAIL);
    steps.put(new JSONArray().put(x.index).put(x.kind).put(x.sha));
   }
   d.put(prep.key,new JSONArray().put(prep.version).put(steps));String value=d.toString();load(value);
   return new Result("Zapisałem punkt odniesienia rutyny "+prep.answer+": "+observations.size()+" kompletnych wyników narzędzi plikowych. Tylko odciski SHA-256, bez starych wartości. Odczyty sekwencyjne, nie atomowy zapis projektu.",value);
  }
  JSONArray old=d.optJSONArray(prep.key);if(old==null||!old.getString(0).equals(prep.version)||old.getJSONArray(1).length()!=observations.size())return new Result(STALE);
  StringBuilder out=new StringBuilder("Porównanie rutyny "+prep.answer+" z punktem odniesienia:");
  for(int i=0;i<observations.size();i++){
   Observation x=observations.get(i);JSONArray before=old.getJSONArray(1).getJSONArray(i);
   if(x.index!=before.getInt(0)||!x.kind.equals(before.getString(1)))return new Result(STALE);
   out.append("\nKrok ").append(x.index).append(" (").append(LABELS.get(x.kind)).append("): ");
   if(x.sha==null)out.append("niepotwierdzony lub niepełny; nie oceniam różnicy.");
   else if(x.sha.equals(before.getString(2)))out.append("wynik bez zmian.");
   else out.append("wynik zmieniony.\nBieżący pomiar: ").append(x.result);
  }
  return new Result(out.append("\nPorównuję wyniki wybranych narzędzi, nie wszystkie bajty plików ani jakość projektu. Nie zapisuję poprzednich wartości i nie uznaję zmiany za poprawę. Kroki bez plików pomijam. Punkt odniesienia bez zmian.").toString());
 }
}
