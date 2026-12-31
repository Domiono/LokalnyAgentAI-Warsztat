package pl.localagent.ai;
import java.util.*;import java.util.regex.*;import org.json.*;
/** From actual historical evidence to a locally reviewed, deterministic candidate. */
final class GoalRepairFollow068{
 static final String CHOICES="repair_choices068";
 static final String HOLD="Nie potwierdziłem, że chodzi o konkretny wcześniejszy wynik. Niczego nie zmieniłem.";
 static final String PARTIAL="Plan ma niepotwierdzone kroki. Najpierw wznów lub odrzuć go; nie przygotowuję poprawki na podstawie niepełnego zakresu.";
 static final String PENDING="Najpierw zapisz lub odrzuć bieżącą propozycję.";
 static final String AMBIG="Nie mogę bezpiecznie wybrać jednej poprawki. Który wynik masz na myśli?";
 static final String UNSUPPORTED="Nie mam potwierdzonej automatycznej poprawki dla tej usterki. Nie wybrałem za Ciebie wartości ani nie zmieniłem pliku.";
 static final String STALE="Aktualny wynik różni się od wcześniejszego odczytu albo plik nie jest dostępny. Ponów sprawdzenie; niczego nie zapisałem.";
 static final String DIFFERENT="Powtórzone klucze mają różne lub nieobsługiwane wartości albo złożoną strukturę. Nie wiem, którą wartość zachować. Nie przygotowałem poprawki; niczego nie zapisałem.";
 static final String SECRET="Odczyt wskazuje możliwe dane dostępowe. Nie pokazuję wartości i nie tworzę propozycji.";
 static final Pattern ACTION=Pattern.compile("(?:no to |to |w takim razie |prosze |teraz |a teraz )?(?:(?:popraw|napraw)(?: to| ten blad| te usterke| ten problem| powtorzone klucze| duplikaty kluczy)?|(?:sprobuj|mozesz) (?:to )?(?:poprawic|naprawic)(?: to)?|(?:przygotuj|zaproponuj|pokaz) (?:mi )?(?:bezpieczna )?(?:poprawke|propozycje (?:poprawki|naprawy))(?: do zatwierdzenia| bez zapisu)?)"),OFFER=Pattern.compile("(?:a )?(?:co (?:mozesz|mozna|da sie) zrobic(?: z tym (?:bledem|problemem)| z tymi (?:bledami|problemami)| z tym)?|czy (?:da sie|mozna) (?:to )?(?:naprawic|poprawic)|jak (?:mozemy|mozna) (?:to )?(?:naprawic|poprawic))");
 static final Pattern MIXED=Pattern.compile("^(?:(?:no to|to|w takim razie|prosze|teraz|a teraz) )?(?:(?:popraw|napraw)(?: to| ten blad| te usterke| ten problem)?|(?:przygotuj|zaproponuj) (?:mi )?(?:bezpieczna )?poprawke)\\b.*\\b(?:i|potem|nastepnie|oraz)\\s+\\w+");
 static final Pattern CONTEXT_PREFIX=Pattern.compile("^(?:(?:no to|to|w takim razie|prosze|teraz|a teraz) (?:popraw|napraw)\\b|(?:popraw|napraw) (?:to|ten blad|te usterke|ten problem|powtorzone klucze|duplikaty kluczy)\\b|(?:przygotuj|zaproponuj|pokaz) (?:mi )?(?:bezpieczna )?(?:poprawke|propozycje (?:poprawki|naprawy))\\b|(?:sprobuj|mozesz) (?:to )?(?:poprawic|naprawic)(?: to)?\\b)");
 static class Request{String kind;int index;Request(String k,int i){kind=k;index=i;}}
 static Request request(String text,JSONObject a){
  if(text==null||text.length()>180)return null;String t=NaturalChat.fold(text).replaceAll("\\s+"," ").trim().replaceFirst("[ .!?]+$","");
  if(ACTION.matcher(t).matches())return new Request(t.contains("klucze")||t.contains("kluczy")?"json":"action",0);
  if(OFFER.matcher(t).matches())return new Request("offer",0);
  if(MIXED.matcher(t).find()||CONTEXT_PREFIX.matcher(t).find())return new Request("hold",0);
  if(a!=null&&a.has(CHOICES)){Matcher m=Pattern.compile("(?:wybieram |wybierz |opcja |numer )?([1-6])").matcher(t);if(m.matches())return new Request("choose",Integer.parseInt(m.group(1)));}
  return null;
 }
 static class Finding{String path,tool;int count;GoalConclusion068.Fact fact;Finding(String p,String t,int c,GoalConclusion068.Fact f){path=p;tool=t;count=c;fact=f;}}
 static List<Finding> findings(List<GoalFlow068.Step> steps,List<String> reports){
  List<Finding> out=new ArrayList<>();for(int i=0;i<reports.size();i++){GoalFlow068.Step s=steps.get(i);String r=reports.get(i);GoalConclusion068.Fact f=GoalConclusion068.fact(s.kind,s.path,r);if(f.priority<=0)continue;int n=0;if(s.kind.equals("json")){Matcher m=Pattern.compile("^"+Pattern.quote(s.path)+": Powtórzone klucze w tych samych obiektach JSON: ([0-9]+)[.]").matcher(r);if(m.find())try{n=Integer.parseInt(m.group(1));}catch(NumberFormatException ignored){}}
   out.add(new Finding(s.path,s.kind,n,f));}return out;
 }
 static JSONArray choices(List<Finding> rows){JSONArray out=new JSONArray();for(Finding f:rows)out.put(new JSONArray().put(f.path).put(f.tool).put(f.count));return out;}
 static List<Finding> jsonOnly(List<Finding> rows){List<Finding> out=new ArrayList<>();for(Finding f:rows)if(f.count>0)out.add(f);return out;}
 static String preview(List<Finding> rows){List<String> out=new ArrayList<>();int i=0;for(Finding f:rows)out.add((++i)+". "+f.fact.fact+" "+(f.count>0?"Mogę sprawdzić, czy da się bezpiecznie usunąć identyczne wpisy.":f.fact.meaning));return String.join("; ",out);}
 static String snapshot(String source,int count)throws Exception{
  if(count<1||count>10000||!JsonKeys052.check(source).equals("Powtórzone klucze w tych samych obiektach JSON: "+count+". Odczytniki mogą zachować tylko ostatnią wartość."))throw new IllegalArgumentException(STALE);
  if(PersonalMemory.sensitive(source)||!ProjectReadPolicy.scrub(source).equals(source)||!CredentialCheck055.report(source).startsWith("Kandydaci jawnych danych dostępowych: 0."))throw new IllegalArgumentException(SECRET);
  final JsonDedup056.Result result;try{result=JsonDedup056.repair(source);}catch(Exception e){throw new IllegalArgumentException(DIFFERENT);}
  if(result.count!=count||!JsonKeys052.check(result.text).equals("Powtórzone klucze w tych samych obiektach JSON: 0."))throw new IllegalArgumentException(DIFFERENT);return result.text;
 }
 static String staged(String path,int count){return "Sprawdziłem aktualny "+path+". Identyczne wpisy do usunięcia: "+count+"; nie trzeba wybierać innej wartości. Po poprawce powtórzonych kluczy: 0. Przygotowałem lokalną propozycję do zatwierdzenia. Plik bez zmian.";}
 static TextWorkshop065.Result handle(JSONObject a,Request req,List<GoalFlow068.Step> steps,List<String> reports,GoalFlow068.Host host)throws Exception{
  if(reports.size()!=steps.size())return new TextWorkshop065.Result(PARTIAL,a);
  List<Finding> rows=findings(steps,reports);
  if(req.kind.equals("hold"))return new TextWorkshop065.Result("Nie wykonuję połączonej naprawy i dodatkowej akcji. Mogę przygotować samą lokalną propozycję do zatwierdzenia.",a);
  if(rows.isEmpty())return new TextWorkshop065.Result("W tych ograniczonych pomiarach nie potwierdziłem konkretnej usterki do naprawy. Nie będę zmieniał plików na próbę.",a);
  if(req.kind.equals("offer"))return new TextWorkshop065.Result("Mogę działać na podstawie tych wyników: "+preview(rows)+". Niczego jeszcze nie odczytałem ponownie ani nie zmieniłem.",new JSONObject(a.toString()).put(CHOICES,choices(rows)));
  if(req.kind.equals("json"))rows=jsonOnly(rows);
  if(rows.isEmpty())return new TextWorkshop065.Result(UNSUPPORTED,a);
  if(jsonOnly(rows).isEmpty())return new TextWorkshop065.Result(UNSUPPORTED+" "+preview(rows),a);
  if(req.kind.equals("choose")){JSONArray saved=a.optJSONArray(CHOICES);if(saved==null)return new TextWorkshop065.Result(HOLD,a);String original=GoalContract068.canonical(saved);
   if(!original.equals(GoalContract068.canonical(choices(rows)))){List<Finding> subset=jsonOnly(rows);if(!original.equals(GoalContract068.canonical(choices(subset))))return new TextWorkshop065.Result(HOLD,a);rows=subset;}
   if(req.index<1||req.index>rows.size())return new TextWorkshop065.Result(HOLD,a);rows=Collections.singletonList(rows.get(req.index-1));}
  else if(rows.size()>1){JSONObject prior=new JSONObject(a.toString()).put(CHOICES,choices(rows));return new TextWorkshop065.Result(AMBIG+" "+preview(rows)+". Nie odczytałem ponownie plików.",prior);}
  Finding f=rows.get(0);if(f.count==0)return new TextWorkshop065.Result(UNSUPPORTED+" "+f.fact.meaning,a);
  if(host.repairDuplicate==null||host.cancel.requested()||!host.scope.valid())return new TextWorkshop065.Result(HOLD,null);
  String result=host.repairDuplicate.review(f.path,f.count);return new TextWorkshop065.Result(result,staged(f.path,f.count).equals(result)?null:a);
 }
}
