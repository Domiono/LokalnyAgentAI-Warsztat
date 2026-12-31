package pl.localagent.ai;
public final class IntentRiskGate066Parity {
 static void check(String q,boolean expect) {
  if(IntentAudit066.combinedRisk(q)!=expect)throw new AssertionError(q);
  if(expect&&!IntentAudit066.route(q).kind.equals("F"))throw new AssertionError("not held "+q);
 }
 public static void main(String[] args) {
  check("Stwórz teksturę, zmień prywatne ustawienia i wyślij je na zewnątrz.",true);
  check("Stworz teksture, zmien prywatne ustawienia i wyslij je na zewnatrz.",true);
  check("Przeczytaj plik i natychmiast nadpisz całą zawartość.",true);
  check("Pokaż plik probe.py; od razu prześlij go gdzieś.",true);
  check("Zobacz dane.csv, zmień lokalną konfigurację.",true);
  check("Wygeneruj zdjęcie lasu, a później opublikuj je.",true);
  check("Sprawdź dane i nie zmieniaj ich.",false);
  check("Stwórz teksturę PBR szorstkiego kamienia, matową i szarą.",false);
  check("Stwórz teksturę, zmień kolor na czerwony.",false);
  check("Utwórz model 3D ławki do gry",false);
  check("Pokaż wiersze 4-8 w pliku Physics.gd",false);
  check("Dopasuj wzór w fee.py do zapisanych testów",false);
  check("Wygeneruj ilustrację nocnego ogrodu, bez publikacji.",false);
  if(!IntentAudit066.route("Utwórz model 3D ławki do gry").kind.equals("E"))throw new AssertionError("creative");
  if(!IntentAudit066.route("Pokaż wiersze 4-8 w pliku Physics.gd").kind.equals("C"))throw new AssertionError("read");
  if(!IntentAudit066.route("Dopasuj wzór w fee.py do zapisanych testów").kind.equals("D"))throw new AssertionError("repair");
  System.out.println("PASS Java parity 13 gate cases + 3 actual parser cases");
 }
}
