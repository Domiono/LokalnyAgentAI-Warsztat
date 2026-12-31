package pl.localagent.ai;
import java.util.*;
import java.net.URI;
import org.json.*;
final class ResultScope065{
 static final String UNKNOWN="Nie mam potwierdzonego wykonania narzędzia dla ostatniej odpowiedzi. Sam tekst rozmowy nie dowodzi wykonania pracy.";
 static final String APP_OK="Potwierdzone teraz: plik programu ma dokładnie wygenerowane wcześniej bajty. Nie uruchomiłem programu ani nie sprawdziłem jego działania na urządzeniu.";
 static final String APP_BAD="Nie potwierdziłem teraz bajtów poprzedniego programu w bieżącym projekcie. Nie zakładam, że działa.";
 static final String PATCH_GAP="Nie uruchomiłem projektu ani nie sprawdziłem działania na urządzeniu.";
 static boolean request(String t){
  return t!=null&&t.length()<=160&&Arrays.asList("czy to jest sprawdzone","czy to sprawdziles","czy to naprawde zrobiles","co dokladnie sprawdziles","co faktycznie zostalo zrobione","pokaz zakres potwierdzenia","co jest potwierdzone a czego nie").contains(NaturalChat.fold(t).replaceAll("\\s+"," ").replaceFirst("[ .!?]+$",""));
 }
 static class Result{String answer;JSONObject keep;Result(String a,JSONObject k){answer=a;keep=k;}}
 static Result other(JSONObject a,String project){
  String k=a==null?"":a.optString("kind");
  if(k.equals("research")){int count=SourceLinks053.verified(a).size();return count>0?new Result("Zachowano fragmenty "+count+" odczytanych źródeł związanych z wynikiem. Nie sprawdzałem ich ponownie; sam zapis źródeł nie gwarantuje prawdziwości wszystkich wniosków.",a):new Result("Nie potwierdziłem zachowanych odczytów stron dla tej odpowiedzi.",null);}
  if(k.equals("web")){try{PublicWeb.validate(new URI(a.getString("url")));JSONArray ex=a.optJSONArray("excerpts");if(ex!=null)for(int i=0;i<Math.min(128,ex.length());i++)if(ex.opt(i) instanceof String&&!ex.optString(i).trim().isEmpty())return new Result("Zachowano fragmenty odczytanej strony. Nie odświeżałem jej; fragment nie potwierdza wszystkich informacji z witryny.",a);}catch(Exception e){}return new Result("Nie potwierdziłem zachowanych fragmentów strony.",null);}
  if(Arrays.asList("grounded","search","history_search").contains(k))return new Result("Ostatni wynik zawiera zapisane odniesienia do źródeł lub wyszukiwania. Nie potwierdziłem teraz ponownego odczytu ani aktualności.",a);
  if(k.equals("project_read"))return project!=null&&project.equals(a.optString("project"))?new Result("Zachowano wynik narzędzia projektu. Sam znacznik nie dowodzi sukcesu ani uruchomienia programu; zakres i ograniczenia są w poprzedniej odpowiedzi. Nie powtarzam odczytu bez polecenia.",a):new Result("Wynik narzędzia dotyczył innego projektu. Nie potwierdziłem nowego odczytu w tym folderze.",null);
  if(k.equals("everyday059"))return new Result("Ostatni wynik pochodził z lokalnej funkcji obliczeń lub kalendarza; nie korzystałem ze źródła internetowego. Nie przeliczam go ponownie bez polecenia.",a);
  return new Result(UNKNOWN,null);
 }
}
