package pl.localagent.ai;
import java.util.*;
import java.util.regex.*;
/** Same-snapshot local diagnosis and one bounded proposal, no application. */
final class ReviewPropose066{
 static final Pattern LEAD=Pattern.compile("(?iu)^najpierw\\s*[:,]?\\s+");
 static final Pattern SPLIT=Pattern.compile("(?iu)\\s*,?\\s+(?:(?:a\\s+)?potem|nast(?:ę|e)pnie|p(?:ó|o)(?:ź|z)niej)\\s+");
 static final Pattern CHOICE=Pattern.compile("^(?:zaproponuj|przygotuj|pokaz) (?:(?:mi )?(?:bezpieczna |mozliwa )?poprawke|propozycje (?:poprawki|naprawy))(?: (?:bez zapisu|do zatwierdzenia))?[.!?]*$");
 static final String HOLD="Nie rozpocząłem diagnozy z propozycją: wskaż jeden lokalny plik i poproś o propozycję poprawki bez zapisu. Nie zmieniam pliku.";
 static final String NONE="Nie potwierdziłem jednej bezpiecznej poprawki. Nie zmieniłem pliku; podaj dokładniej oczekiwane zachowanie.";
 static final String PENDING="Najpierw zapisz lub odrzuć bieżącą propozycję.";
 static final String SECRET="Odczyt wskazuje możliwe dane dostępowe. Nie pokazuję wartości i nie tworzę propozycji.";
 static String request(String text){
  if(text==null)return null;Matcher m=LEAD.matcher(text);if(!m.lookingAt())return null;
  String[] rows=SPLIT.split(text.substring(m.end()),-1);if(rows.length<2||!NaturalChat.fold(rows[1]).matches("^(?:zaproponuj|przygotuj|pokaz)\\b.*"))return null;
  if(rows.length!=2||text.length()>400||PersonalMemory.sensitive(text)||!ProjectReadPolicy.scrub(text).equals(text)||!CHOICE.matcher(NaturalChat.fold(rows[1])).matches())return "";
  String path=FileDiagnosis056.request(rows[0]);return path==null?"":path;
 }
 static class Result{final String next,reason;Result(String n,String r){next=n;reason=r;}}
 static Result candidate(String path,String source)throws Exception{
  if(!CredentialCheck055.report(source).startsWith("Kandydaci jawnych danych dostępowych: 0.")||PersonalMemory.sensitive(source)||!ProjectReadPolicy.scrub(source).equals(source))return new Result(null,SECRET);
  if(path.toLowerCase(Locale.ROOT).endsWith(".json")){
   ArrayList<Result> results=new ArrayList<>();
   try{JsonDedup056.Result r=JsonDedup056.repair(source);if(r.count>0)results.add(new Result(r.text,"Usuwam tylko identyczne wcześniejsze wpisy JSON; ostatnie wartości pozostają."));}catch(Exception ignored){}
   try{JsonTrailing054.Result r=JsonTrailing054.repair(source);if(r.count>0)results.add(new Result(r.text,"Usuwam wyłącznie końcowe przecinki; wynik przechodzi ścisłą kontrolę JSON."));}catch(Exception ignored){}
   return results.size()==1?results.get(0):new Result(null,NONE);
  }
  try{BoundedRepair052.Result r=BoundedRepair052.prepare(new BoundedRepair052.Request("mean",path),source);return new Result(r.text,"Średnia wymaga sumy przed dzieleniem. "+r.desc);}catch(Exception e){return new Result(null,NONE);}
 }
}
