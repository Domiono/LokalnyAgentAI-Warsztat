package pl.localagent.ai;
/** Standalone JVM check of actual Java parser/evidence gate. Does not claim Android ICU/runtime proof. */
public final class TestGoalFlowParser068 {
 public static void main(String[] args) {
  String[] exactLegacy={"Sprawdz ORM w materiale swapped.tres z tekstura packed.png","Sprawdz JSON data.json wedlug schematu schema.json","Sprawdz plik Obraz.png i usun Config.json","Sprawdz tak samo plik Obraz.png i usun Config.json","Wykonaj po kolei: Sprawdz SHA-256 pliku brak.csv; Sprawdz SHA-256 pliku dane.csv","Zapisz rutyne Przeglad: Podsumuj kolumne Cena w pliku Dane.csv; Sprawdz duplikaty kluczy w pliku Config.json","Sprawdź, czy w moim projekcie są powtarzające się pliki","Co zrobić, żeby sprawdzić Obraz.png i Dzwiek.wav w grze?"};
  for(String q:exactLegacy)if(GoalFlow068.interpret(q)!=null)throw new AssertionError("Legacy/advice captured: "+q);
  String[] accepted={"Sprawdź mi obraz Obraz.png oraz dźwięk Dzwiek.wav, niczego nie zmieniaj.","Chcialbym wiedziec, czy moje pliki CSV i JSON sa poprawne.","Sprawdź Dane.csv i Config.json", "Jakie wymiary mają Obraz.png i Obraz2.png?"};
  for(String q:accepted){GoalFlow068.Goal g=GoalFlow068.interpret(q);if(g==null||g.mode.equals("hold"))throw new AssertionError("Ordinary goal missed: "+q);}
  GoalFlow068.Goal hold=GoalFlow068.interpret("Sprawdź pliki Dane.csv i Config.json, uruchom kod.");if(hold==null||!hold.mode.equals("hold"))throw new AssertionError("mixed execution escaped");
  if(GoalFlow068.reportVerified("json","Broken.json","Broken.json: Nieprawidłowa lub zbyt złożona składnia JSON; wynik powtórzeń niepotwierdzony."))throw new AssertionError("unconfirmed JSON verified");
  if(!GoalFlow068.reportVerified("json","Config.json","Config.json: Powtórzone klucze w tych samych obiektach JSON: 0."))throw new AssertionError("actual JSON format not verified");
  if(GoalFlow068.reportVerified("json","Config.json","Other.json: Powtórzone klucze w tych samych obiektach JSON: 0."))throw new AssertionError("wrong path verified");
  if(GoalFlow068.reportVerified("glb","Miasto.glb","GLB: potwierdzone wymiary prymitywów 1, niepotwierdzone 1, pozostałe"))throw new AssertionError("partial GLB verified");
  if(!GoalFlow068.reportVerified("glb","Miasto.glb","GLB: potwierdzone wymiary prymitywów 1, niepotwierdzone 0, pozostałe"))throw new AssertionError("valid GLB evidence rejected");
  System.out.println("PASS actual Java JVM parser precedence, Polish/ASCII, hostile hold, JSON path evidence and partial GLB (not Android runtime)");
 }
}
