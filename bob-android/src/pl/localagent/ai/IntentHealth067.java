package pl.localagent.ai;
import java.util.*;
import org.json.*;
/** Explicit re-audit of current learned read shortcuts and exact-definition quarantine. */
final class IntentHealth067{
 static final String KEY="intent_health067",BAD="Nie potwierdziłem audytu zapamiętanych odczytów. Wybierz folder projektu i sprawdź jego lokalne pliki.",
 HELD="Zapamiętany odczyt nie został potwierdzony w ostatnim audycie tej definicji. Nie proponuję go. Popraw plik i napisz „Sprawdź wszystkie zapamiętane odczyty projektu” albo zastąp skrót.",
 STALE="Projekt, poprawki intencji lub wyniki audytu zmieniły się podczas sprawdzania. Poprzedni zapis bez zmian.";
 static final int LIMIT=32768;
 static String request(String text){
  if(text==null||text.length()>200)return null;String t=NaturalChat.fold(text).replaceAll("[ .!?]+$","");
  if(Arrays.asList("sprawdz wszystkie zapamietane odczyty projektu","przeprowadz audyt zapamietanych odczytow projektu").contains(t))return "audit";
  if(t.equals("pokaz wyniki audytu odczytow projektu"))return "list";
  if(t.equals("usun wyniki audytu odczytow projektu"))return "clear";
  return null;
 }
 static boolean sha(Object value){return value instanceof String&&ExampleMemory059.SHA.matcher((String)value).matches();}
 static String definition(JSONArray row)throws Exception{return ExampleMemory059.digest(row.toString());}
 static String key(String p,String d)throws Exception{return ExampleMemory059.digest(p+"\n"+d);}
 static void need(boolean b)throws Exception{if(!b)throw new java.io.IOException(BAD);}
 static JSONObject load(String raw)throws Exception{
  need(raw!=null&&raw.length()<=LIMIT);JsonFormat052.validate(raw);JSONObject d=new JSONObject(raw);need(d.length()<=96);
  for(Iterator<String> it=d.keys();it.hasNext();){String k=it.next();JSONArray r=d.getJSONArray(k);need(r.length()==5&&sha(r.get(0))&&sha(r.get(1))&&k.equals(key(r.getString(0),r.getString(1)))&&Arrays.asList("valid","incomplete","missing","parser").contains(r.get(2))&&(r.get(3) instanceof Integer||r.get(3) instanceof Long)&&r.getLong(3)>0&&r.getLong(3)<4102444800000L);
   need(r.getString(2).equals("valid")?sha(r.get(4)):r.isNull(4));
  }return d;
 }
 static boolean blocked(String raw,String project,JSONArray row)throws Exception{JSONArray item=load(raw).optJSONArray(key(project,definition(row)));return item!=null&&!item.getString(2).equals("valid");}
 static String label(String s){switch(s){case "valid":return "kompletny odczyt";case "missing":return "brak dostępnego pliku";case "parser":return "zmienił się parser lub skrót nie jest już obsługiwany";default:return "odczyt niepełny lub niedostępny";}}
 static class Observation{final String status,evidence;Observation(String s,String e){status=s;evidence=e;}Observation(String s){this(s,null);}}
 static Observation observed(JSONArray row,ReadonlyBatch065.Reader reader,IntentCorrections066.Exists exists){
  IntentCorrections066.Target t;
  try{if(!IntentCorrections066.phraseOk(row.getString(0)))return new Observation("parser");t=IntentCorrections066.target(row.getString(1));if(!t.fingerprint.equals(row.getString(2)))return new Observation("parser");}
  catch(Exception e){return new Observation("parser");}
  try{
   if(!exists.check(t.path))return new Observation("missing");
   List<RoutineBaseline065.Observation> values=RoutineBaseline065.observe(t.plan,reader);
   if(values.size()==1&&values.get(0).sha!=null)return new Observation("valid",values.get(0).sha);
   return new Observation("incomplete");
  }catch(Exception e){return new Observation("incomplete");}
 }
 static String report(JSONObject rows,JSONObject d,String project,String mode)throws Exception{
  if(rows==null||rows.length()==0)return "Nie mam zapisanych poprawek intencji w tym projekcie.";
  List<String> keys=new ArrayList<>();rows.keys().forEachRemaining(keys::add);Collections.sort(keys);
  StringBuilder out=new StringBuilder(mode.equals("audit")?"Audyt zapamiętanych odczytów tego projektu:":"Ostatni zapis audytu odczytów tego projektu:");
  int valid=0,held=0,unknown=0;
  for(String k:keys){JSONArray row=rows.getJSONArray(k),state=d.optJSONArray(key(project,definition(row)));out.append("\n• ").append(row.getString(0)).append(": ");
   if(state==null){out.append("brak zapisanego audytu.");unknown++;}else{String status=state.getString(2);out.append(label(status));if(status.equals("valid")){valid++;out.append(".");}else{held++;out.append("; propozycja wstrzymana.");}}
  }
  return out.append("\nPotwierdzone ").append(valid).append("/").append(rows.length()).append("; wstrzymane ").append(held).append("; bez audytu ").append(unknown).append(".\nTo wyniki lokalnych odczytów z chwili kontroli, nie trwała gwarancja. Nie zapisuję wartości, nie uruchamiam projektu. Po poprawie plików przeprowadź audyt ponownie; inne skróty bez zmian.").toString();
 }
 static class Result{final String answer,updated;Result(String a,String u){answer=a;updated=u;}Result(String a){this(a,null);}}
 static Result apply(String raw,String lessonRaw,String project,String mode,ReadonlyBatch065.Reader reader,IntentCorrections066.Exists exists)throws Exception{
  JSONObject d=load(raw),rows=IntentCorrections066.load(lessonRaw).optJSONObject(project);
  if(mode.equals("list"))return new Result(report(rows,d,project,mode));
  JSONObject next=new JSONObject();for(Iterator<String> it=d.keys();it.hasNext();){String k=it.next();JSONArray row=d.getJSONArray(k);if(!row.getString(0).equals(project))next.put(k,row);}
  String answer;
  if(mode.equals("clear"))answer="Usunąłem wyniki audytu tego projektu. Zapamiętane skróty bez zmian; ich aktualna kompletność niepotwierdzona.";
  else if(mode.equals("audit")){
   if(rows!=null){for(Iterator<String> it=rows.keys();it.hasNext();){JSONArray row=rows.getJSONArray(it.next());Observation o=observed(row,reader,exists);String df=definition(row);next.put(key(project,df),new JSONArray().put(project).put(df).put(o.status).put(CaptureTime053.now()).put(o.evidence==null?JSONObject.NULL:o.evidence));}}
   answer=report(rows,next,project,mode);
  }else return new Result(BAD);
  String updated=next.toString();load(updated);return new Result(answer,updated);
 }
}
