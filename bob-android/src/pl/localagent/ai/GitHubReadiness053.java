package pl.localagent.ai;
import org.json.*;
import java.util.Arrays;
final class GitHubReadiness053{
 static boolean request(String text){return Arrays.asList("sprawdz polaczenie z githubem","sprawdz czy github dziala","czy github dziala","sprawdz dostep do githuba","sprawdz warsztat github").contains(NaturalChat.fold(text).replaceFirst("(?<![ .!?])[ .!?]+$",""));}
 static String report(GitHubControl repo){
  if(repo==null)return (WorkshopSetup.publicStatus()?"Publiczny odczyt warsztatu potwierdzony.":"Nie potwierdziłem publicznego odczytu warsztatu.")+" Brak połączonej sesji GitHub do działania. Nie sprawdzałem zapisu ani nie uruchamiałem zadań.";
  try{JSONObject info=repo.checkReadiness();return "Odczyt wybranego repozytorium potwierdzony: "+info.getString("repo")+"."+(info.isNull("workflows")?" Nie potwierdziłem odczytu workflow.":" Liczba aktywnych workflow w pierwszych 30 wynikach: "+info.getInt("workflows")+".")+" Nie sprawdzałem uprawnień zapisu, nie utworzyłem gałęzi i nie uruchamiałem zadań.";}
  catch(Exception e){return "Nie potwierdziłem aktualnego odczytu wybranego repozytorium. Nie zmieniałem ustawień, nie uruchamiałem zadań.";}
 }
}
