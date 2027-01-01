package pl.localagent.ai;
import java.util.UUID;
/** Ephemeral one-use local-only choice. No source access or persistent capability. */
final class LocalDiagnosticChoice072{
 static final String LABEL="Sprawdź połączenia funkcji Python";
 static final String NOTE="Narzędzie lokalne (nie wymaga modelu): sprawdza proste wywołania funkcji Python w 3–8 widocznych plikach jednego folderu. Tylko odczyt, bez internetu, uruchamiania kodu i zapisu.";
 static final String HOLD="Zakres wyboru zmienił się. Nie potwierdziłem wyniku ani nie zmieniłem projektu.";
 static final String INCONCLUSIVE="Nie potwierdziłem wyniku kontroli prostych wywołań w obsługiwanym zakresie. Nie uruchomiłem kodu ani nie zmieniłem projektu.";
 final String token=UUID.randomUUID().toString(),scope;final long expires;private boolean used;
 LocalDiagnosticChoice072(String owner,long now){if(owner==null||owner.isEmpty())throw new IllegalArgumentException();scope=owner;expires=now+180000;}
 synchronized boolean take(String id,String current,boolean consent,long now){
  if(used||!consent||!token.equals(id)||!scope.equals(current)||now>expires)return false;
  used=true;return true;
 }
}
