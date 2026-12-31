package pl.localagent.ai;
import java.io.IOException;
import java.util.*;
import org.json.JSONObject;

/** Find repairs for all failing independently saved numeric tests; 1–3 files. */
final class ProjectExampleRepair065 {
 static final String BAD="Nie potwierdziłem kompletnego zestawu zapisanych testów projektu. Nie przygotowałem poprawki.",STALE="Projekt, pliki lub zapisane testy zmieniły się od przygotowania grupy. Ponów diagnozę.";
 static boolean request(String t){
  return Arrays.asList("napraw bledy z zapisanych testow projektu","znajdz i napraw niezaliczone testy projektu","napraw projekt wedlug zapisanych testow","dopasuj projekt do zapisanych testow").contains(NaturalChat.fold(t).trim().replaceAll("\\s+"," ").replaceAll("[ .!?]+$",""));
 }
 static class Result{
  final String answer,marker;final Map<String,String> edits,sources;
  Result(String a,String marker,Map<String,String> e,Map<String,String> s){answer=a;this.marker=marker;edits=e;sources=s;}
 }
 interface NegativeGuard {boolean blocked(String path,String source,String next)throws Exception;}
 static final class NegativeHold extends IOException {NegativeHold(String text){super(text);}}
 static void negativeGuard(Result r,NegativeGuard guard)throws Exception{
  for(Map.Entry<String,String> e:r.edits.entrySet()){
   try{if(guard.blocked(e.getKey(),r.sources.get(e.getKey()),e.getValue()))throw new NegativeHold(e.getKey()+": "+NegativeLesson065.BLOCK+" Nie przygotowałem częściowej poprawki.");}
   catch(NegativeLesson065.Unavailable unavailable){throw new NegativeHold(e.getKey()+": "+NegativeLesson065.UNAVAILABLE+" Nie przygotowałem częściowej poprawki.");}
  }
 }
 static Result scan(String raw,String project,ProjectRegression059.Inventory inventory,ProjectAudit052.Reader reader)throws Exception{
  JSONObject data=ExampleMemory059.checked(raw);List<String> files=ProjectRegression059.sorted(inventory.files());if(files==null)throw new IOException(BAD);
  Map<String,String> snapshot=new TreeMap<>(),edits=new TreeMap<>();List<String> failed=new ArrayList<>(),blocked=new ArrayList<>();int tests=0,ok=0;
  for(String p:files){
   if(!data.has(ExampleMemory059.digest(project+"\n"+p)))continue;
   String source=ProjectRegression059.read(reader,p);snapshot.put(p,source);
   try{
    ExampleMemory059.Result v=ExampleMemory059.apply(raw,project,new ExampleMemory059.Request("patch",p,null),p,source);
    if(v.count<1)throw new IOException(BAD);tests+=v.count;ok+=v.passed;
    if(v.passed==v.count)continue;failed.add(p);
    ExampleRepair059.Result plan=ExampleRepair059.plan(raw,project,p,source);if(plan.proposal==null){blocked.add(p);continue;}edits.put(p,plan.proposal);
   }catch(Exception e){blocked.add(p);}
  }
  if(!files.equals(ProjectRegression059.sorted(inventory.files())))throw new IOException(STALE);
  StringBuilder stamp=new StringBuilder(project).append('\n').append(ExampleMemory059.digest(raw));
  for(Map.Entry<String,String> e:snapshot.entrySet()){
   if(!e.getValue().equals(ProjectRegression059.read(reader,e.getKey())))throw new IOException(STALE);
   stamp.append('\n').append(e.getKey()).append(':').append(ExampleMemory059.digest(e.getValue()));
  }
  stamp.append("\nedits");for(Map.Entry<String,String> e:edits.entrySet())stamp.append('\n').append(e.getKey()).append(':').append(ExampleMemory059.digest(e.getValue()));
  String marker=ExampleMemory059.digest(stamp.toString());
  if(snapshot.isEmpty())return new Result("Brak zapisanych testów liczbowych w tym projekcie.",marker,Collections.emptyMap(),snapshot);
  String answer="Sprawdziłem zapisane niezależne testy w widocznych plikach projektu: pliki "+snapshot.size()+", zaliczone "+ok+"/"+tests+"; pliki z niezaliczonymi próbami "+failed.size()+".";
  if(!blocked.isEmpty()){List<String> held=new ArrayList<>(new TreeSet<>(blocked));return new Result(answer+" Nie umiem jednoznacznie poprawić: "+String.join(", ",held.subList(0,Math.min(6,held.size())))+". Nie przygotowałem częściowej poprawki.",marker,Collections.emptyMap(),snapshot);}
  if(failed.isEmpty())return new Result(answer+" Nie przygotowałem poprawki, wszystkie sprawdzone próby przechodzą.",marker,Collections.emptyMap(),snapshot);
  int bytes=0;for(String p:edits.keySet())bytes+=snapshot.get(p).getBytes(java.nio.charset.StandardCharsets.UTF_8).length;
  if(edits.size()>3||(edits.size()>1&&bytes>4000))return new Result(answer+" Zbyt duża grupa. Nie przygotowałem częściowej poprawki.",marker,Collections.emptyMap(),snapshot);
  return new Result(answer+" Znalazłem jedną poprawkę dla każdego z "+edits.size()+" plików: "+String.join(", ",edits.keySet())+". Wszystkie zapisane porównywalne próby po propozycji przechodzą. Przejrzyj i zatwierdź zapis; nie uruchomiłem projektu ani nie zmieniłem plików.",marker,edits,snapshot);
 }
}
