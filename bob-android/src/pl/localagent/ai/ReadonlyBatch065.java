package pl.localagent.ai;
import java.util.*;
import java.util.regex.*;
import org.json.*;

final class ReadonlyBatch065 {
 static final String BAD="Plan nie został uruchomiony. Podaj 2–6 osobnych lokalnych sprawdzeń po średnikach lub w nowych wierszach: przeliczenia jednostek, daty, statystyki CSV, klucze JSON, wymiary GLB lub SHA-256.";
 static final String PRIVATE="Plan nie został uruchomiony: użyj zwykłych poleceń bez danych dostępowych.";
 static final String FAIL="Nie potwierdziłem odczytu tego kroku w wybranym projekcie.";
 static final Pattern LEAD=Pattern.compile("^(?:zrob|wykonaj|sprawdz|policz) (?:po kolei|kolejno)\\s*:");
 static List<String> request(String text){
  if(text==null||!LEAD.matcher(NaturalChat.fold(text)).lookingAt())return null;
  if(text.length()>1440)return Collections.emptyList();List<String> rows=new ArrayList<>();
  for(String raw:text.substring(text.indexOf(':')+1).split("[;\\n]+")){String s=raw.trim().replaceFirst("^(?:[1-6][.)]|[-•]) +","");if(s.isEmpty())continue;if(s.length()>240)return Collections.emptyList();rows.add(s);}
  return rows.size()>=2&&rows.size()<=6?rows:Collections.emptyList();
 }
 static class Step{String kind;String[] args;String context;Step(String k,String[] a,String c){kind=k;args=a;context=c;}}
 static class Plan{List<Step> steps;String error;Plan(List<Step>s,String e){steps=s;error=e;}}
 static Plan plan(List<String> rows){
  if(rows.isEmpty())return new Plan(null,BAD);ArrayList<Step> out=new ArrayList<>();String previous=null;
  for(int i=0;i<rows.size();i++){
   String text=rows.get(i);if(PersonalMemory.sensitive(text)||!ProjectReadPolicy.scrub(text).equals(text))return new Plan(null,PRIVATE);
   String[] csv=CsvStats054.request(text),hash=FileHash055.request(text);String json=JsonKeys052.requested(text),glb=GlbBounds059.request(text);
   int n=(csv==null?0:1)+(hash==null?0:1)+(json==null?0:1)+(glb==null?0:1);
   String hold="Plan nie został uruchomiony: krok "+(i+1)+" nie jest obsługiwanym lokalnym odczytem. Żadnego polecenia nie wykonuję przez model, internet ani powłokę.";
   if(n>1)return new Plan(null,hold);
   if(n==1){previous=null;if(csv!=null)out.add(new Step("csv",csv,null));else if(hash!=null)out.add(new Step("hash",hash,null));else if(json!=null)out.add(new Step("json",new String[]{json},null));else out.add(new Step("glb",new String[]{glb},null));}
   else{Everyday059.Result r=Everyday059.run(text,previous);if(r==null)return new Plan(null,hold);previous=r.context;out.add(new Step("everyday",new String[]{r.answer},r.context));}
  }
  return new Plan(out,null);
 }
 interface Reader{String read(String kind,String[] args)throws Exception;}
 static class Result{String answer,context;boolean project;Result(String a,String c,boolean p){answer=a;context=c;project=p;}}
 static Result execute(Plan p,Reader reader){
  StringBuilder out=new StringBuilder("Wyniki planu lokalnych odczytów:");String last=null;boolean project=false;int i=0;
  for(Step s:p.steps){last=s.context;String answer;
   try{if(s.kind.equals("everyday"))answer=s.args[0];else{project=true;answer=reader.read(s.kind,s.args);}if(answer==null||answer.length()>1000)answer=FAIL;}
   catch(Exception e){answer=FAIL;}
   out.append("\n").append(++i).append(". ").append(answer);
  }
  return new Result(out+"\nKażdy krok ma osobny wynik. Nie uruchamiam kodu ani sieci i nie zmieniam plików.",last,project);
 }
}
