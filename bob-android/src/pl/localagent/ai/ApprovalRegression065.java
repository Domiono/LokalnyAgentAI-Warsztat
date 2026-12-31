package pl.localagent.ai;
import java.util.*;
import org.json.*;
final class ApprovalRegression065{
 static final String STALE="Projekt, poprawka albo zapisane testy zmieniły się podczas kontroli. Zapis zatrzymany.";
 static final String UNAVAILABLE=" Nie potwierdziłem automatycznej kontroli zapisanych testów; zapis nie jest potwierdzeniem działania.";
 static final class Result{final boolean blocked;final String message;Result(boolean b,String m){blocked=b;message=m;}}
 static Result evaluate(String raw,String project,Map<String,String> before,Map<String,String> after)throws Exception{
  JSONObject data;try{data=ExampleMemory059.checked(raw);}catch(Exception e){return new Result(false,UNAVAILABLE);}
  int tested=0,missing=0,unknown=0,lost=0;List<String> bad=new ArrayList<>();
  for(Map.Entry<String,String> e:new TreeMap<>(after).entrySet()){
   String p=e.getKey();if(!FunctionProbe059.safe(p)||!data.has(ExampleMemory059.digest(project+"\n"+p))){missing++;continue;}
   if(!before.containsKey(p)){unknown++;continue;}
   ExampleMemory059.Result a=null,b=null;
   try{ExampleMemory059.Request req=new ExampleMemory059.Request("patch",p,null);a=ExampleMemory059.apply(raw,project,req,p,before.get(p));b=ExampleMemory059.apply(raw,project,req,p,e.getValue());}catch(Exception ignored){}
   if(a==null||b==null||a.count<1||a.count!=b.count){unknown++;continue;}
   tested+=a.count;int n=Integer.bitCount(a.mask&~b.mask);if(n>0){lost+=n;bad.add(ProjectAudit052.label(p)+": "+n);}
  }
  if(lost>0)return new Result(true,"Zatrzymałem zapis: potwierdzone regresje zapisanych prób: "+lost+". "+String.join(", ",bad)+". Popraw propozycję; pliki pozostały bez zmian.");
  return new Result(false," Automatyczna kontrola zapisanych prób: "+tested+" porównanych, brak potwierdzonej regresji; pliki bez prób "+missing+", nieporównywalne "+unknown+". To nie test całej aplikacji.");
 }
}
