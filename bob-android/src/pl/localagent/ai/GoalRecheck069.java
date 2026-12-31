package pl.localagent.ai;
import java.util.*;
import org.json.*;
/** Explicit same-goal fresh verification, no separate scheduler. */
final class GoalRecheck069{
 static final String HOLD="Nie potwierdziłem świeżej kontroli dokładnie tego samego zakończonego celu. Poprzedni raport pozostaje historyczny; nie przedstawiam go jako aktualnego.";
 static final Set<String> REQUESTS=new HashSet<>(Arrays.asList("sprawdz ponownie ten wynik","sprawdz jeszcze raz ten wynik","zweryfikuj jeszcze raz ten wynik","ten wynik jest nieaktualny sprawdz ponownie","wynik jest nieaktualny sprawdz ponownie","ten wynik sie nie zgadza sprawdz ponownie","wynik sie nie zgadza sprawdz jeszcze raz","sprawdz ponownie ten plan","powtorz odczyty tego planu","odczytaj te pliki jeszcze raz"));
 static boolean request(String text){return text!=null&&text.length()<=160&&REQUESTS.contains(NaturalChat.fold(text).replace(","," ").replaceAll("\\s+"," ").trim().replaceFirst("[ .!?]+$",""));}
 static class Temporary implements GoalRunner068.Store{String raw;public String load(){return raw;}public void save(String s){raw=s;}public void clear(){raw=null;}}
 static String comparison(List<GoalFlow068.Step> steps,List<String> old,JSONArray fresh)throws Exception{
  List<String> now=new ArrayList<>();int changed=0;for(int i=0;i<fresh.length();i++){String s=fresh.getJSONObject(i).getJSONObject("result").getString("message");now.add(s);if(!s.equals(old.get(i)))changed++;}
  StringBuilder out=new StringBuilder("Świeża kontrola: "+steps.size()+"/"+steps.size()+" potwierdzonych odczytów. Różne raporty: "+changed+", bez różnicy w mierzonym wyniku: "+(steps.size()-changed)+".");
  for(int i=0;i<steps.size();i++){GoalFlow068.Step step=steps.get(i);out.append("\n").append(i+1).append(". ").append(step.path).append(" — ").append(ArtifactIntent065.label(step.kind)).append(now.get(i).equals(old.get(i))?" [wynik bez różnicy]:\n":" [wynik różny]:\n").append(now.get(i));}
  return out.append("\nPorównałem wyłącznie wyniki kolejnych odczytów z poprzednim raportem, nie całą zawartość plików ani przyczynę zmiany. Poprzedni raport dotyczy czasu poprzedniego odczytu. Nie zmieniłem plików.").toString();
 }
}
