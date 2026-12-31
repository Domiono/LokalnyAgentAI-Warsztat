package pl.localagent.ai;
import java.util.*;
import java.util.regex.*;
import org.json.*;
final class SymptomRepair066{
 static final String STALE="Projekt, dowody lub zapisane próby zmieniły się podczas diagnozy. Ponów polecenie.",AMBIG="Znalazłem kilka powiązanych plików z niezaliczonymi próbami. Nie zmieniam ich w ciemno; doprecyzuj objaw.";
 static boolean request(String t){return t.length()<=300&&!DiagnosisProtocol.named(t)&&(DiagnosisProtocol.symptom(t)||Pattern.compile("\\b(?:zaniza|zawyza|przeklamuje|nie gra|wariuje|liczy za (?:malo|duzo))\\b").matcher(NaturalChat.fold(t)).find())&&Pattern.compile("\\b(?:napraw|popraw|ogarnij|zaradz|usun blad|zrob z tym porzadek)\\b").matcher(NaturalChat.fold(t)).find();}
 static class Result{final String answer,path,next,marker;Result(String a,String p,String n,String m){answer=a;path=p;next=n;marker=m;}}
 static Result scan(Set<String> inventory,Map<String,String> sources,String raw,String project,String task)throws Exception{
  JSONObject data=ExampleMemory059.checked(raw);if(data.length()==0)return null;
  DiagnosisProtocol.Scan facts=DiagnosisProtocol.rank(new JSONArray(sources.keySet()),sources::get,task);if(facts.skipped>0)return null;
  Set<String> terms=new HashSet<>(DiagnosisProtocol.keywords(task));List<String> relevant=new ArrayList<>();Map<String,ExampleMemory059.Result> results=new HashMap<>();
  Map<String,DiagnosisProtocol.Candidate> ranked=new HashMap<>();for(DiagnosisProtocol.Candidate c:facts.candidates)ranked.put(c.path,c);
  for(Map.Entry<String,String> entry:new TreeMap<>(sources).entrySet()){
   String p=entry.getKey(),source=entry.getValue();if(DiagnosisProtocol.testFile(p))continue;DiagnosisProtocol.Candidate c=ranked.get(p);
   if(!FunctionProbe059.safe(p)||!data.has(ExampleMemory059.digest(project+"\n"+p)))continue;
   Set<String> matches=new HashSet<>();for(String line:DiagnosisEvidence065.masked(source.replace("\r\n","\n").replace("\r","\n").split("\n",-1),p.substring(p.lastIndexOf('.')).toLowerCase(Locale.ROOT))){Set<String> m=DiagnosisEvidence065.tokens(line);m.retainAll(terms);matches.addAll(m);}
   if(matches.isEmpty()&&(c==null||c.exam.dependencies.length()==0))continue;
   ExampleMemory059.Result a=null;try{a=ExampleMemory059.apply(raw,project,new ExampleMemory059.Request("patch",p,null),p,source);}catch(Exception ignored){}
   if(a!=null&&a.count>0&&a.passed<a.count){relevant.add(p);results.put(p,a);}
  }
  if(relevant.isEmpty())return null;
  if(relevant.size()!=1)return new Result(AMBIG,null,null,null);
  String p=relevant.get(0),source=sources.get(p);ExampleMemory059.Result a=results.get(p);
  ExampleRepair059.Result chosen;
  try{chosen=ExampleRepair059.plan(raw,project,p,source);}catch(Exception e){return new Result("Powiązany plik: "+ProjectAudit052.label(p)+". Nie umiem bezpiecznie przygotować jednej poprawki. Nie zmieniłem projektu.",null,null,null);}
  if(chosen.proposal==null){
   if(chosen.extra!=null){
    JSONObject marks=new JSONObject();for(Map.Entry<String,String> e:new TreeMap<>(sources).entrySet())marks.put(e.getKey(),ExampleMemory059.digest(e.getValue()));
    JSONArray args=new JSONArray();for(double value:chosen.extra)args.put(value);
    String marker=new JSONObject().put("project",project).put("task",task).put("files",marks).put("inventory",ExampleMemory059.digest(new JSONArray(new TreeSet<>(inventory)).toString())).put("tests",ExampleMemory059.digest(raw)).put("path",p).put("source",ExampleMemory059.digest(source)).put("args",args).toString();
    String question=chosen.answer.split("Napisz „Zapisz wynik",2)[0].trim()+" Podaj samą oczekiwaną liczbę. Zapiszę tę dodatkową próbę i ponownie sprawdzę poprawkę; kod nie zostanie zapisany bez zatwierdzenia.";
    return new Result("Powiązany plik: "+ProjectAudit052.label(p)+". "+question,p,null,marker);
   }
   return new Result("Powiązany plik: "+ProjectAudit052.label(p)+". "+chosen.answer+" Nie zmieniłem projektu.",null,null,null);
  }
  String next=chosen.proposal;ExampleMemory059.Result b=ExampleMemory059.apply(raw,project,new ExampleMemory059.Request("patch",p,null),p,next);
  if(b.count!=a.count||b.passed!=b.count)return new Result("Nie potwierdziłem naprawy zapisanych prób.",null,null,null);
  if(source.contains("\r\n")&&!source.replace("\r\n","").contains("\n"))next=next.replace("\r\n","\n").replace("\n","\r\n");
  JSONObject marks=new JSONObject();for(Map.Entry<String,String> e:new TreeMap<>(sources).entrySet())marks.put(e.getKey(),ExampleMemory059.digest(e.getValue()));
  String marker=new JSONObject().put("project",project).put("task",task).put("files",marks).put("inventory",ExampleMemory059.digest(new JSONArray(new TreeSet<>(inventory)).toString())).put("tests",ExampleMemory059.digest(raw)).put("path",p).put("new",ExampleMemory059.digest(next)).toString();
  return new Result("Powiązany plik: "+ProjectAudit052.label(p)+". Zapisane niezależne próby: przed "+a.passed+"/"+a.count+", po propozycji "+b.passed+"/"+b.count+". Przygotowałem zmianę tylko w tym pliku. Zatwierdź zapis; nie uruchomiłem projektu ani nie zmieniłem plików.",p,next,marker);
 }
 static JSONObject anchor(String marker)throws Exception{
  JSONObject a=new JSONObject(marker);
  return new JSONObject().put("kind","project_read").put("scope",ExampleRepair059.SCOPE).put("path",a.getString("path")).put("project",a.getString("project")).put("source",a.getString("source")).put("tests",a.getString("tests")).put("symptom066",marker);
 }
 static Double replyValue(String text,JSONObject prior){
  if(prior==null||prior.optString("symptom066").isEmpty())return null;
  Double explicit=ExampleRepair059.answerRequest(text);if(explicit!=null)return explicit;
  Matcher m=Pattern.compile("(?:powinno byc |wynik to |wynik |ma byc )?(-?[0-9]{1,6}(?:[.,][0-9]{1,6})?)").matcher(NaturalChat.fold(text).trim().replaceAll("[ .!?]+$",""));
  return m.matches()?Double.valueOf(m.group(1).replace(',','.')):null;
 }

}
