package pl.localagent.ai;
import java.util.*;
import java.util.regex.*;
final class FileDiagnosis056 {
 static final String PATH="([A-Za-z0-9_/-][A-Za-z0-9_./-]{0,155}\\.(?:json|gd|py))";
 static final String[] LEADS={
 "co jest nie tak (?:w|z) (?:pliku |plikiem )?",
 "dlaczego (?:plik )?","czemu (?:plik )?",
 "(?:możesz|mozesz) (?:mi )?(?:sprawdzić|sprawdzic) co jest nie tak (?:w|z) (?:pliku |plikiem )?",
 "(?:sprawdź|sprawdz|zdiagnozuj) (?:co jest nie tak (?:w|z) (?:pliku |plikiem )?|problemy w (?:pliku )?|plik )?"};
 static String request(String text){
  if(text==null||text.length()>240)return null;
  String t=text.trim().replaceAll("[ \\t]+"," ");
  for(int i=0;i<LEADS.length;i++){
   String tail=i==1||i==2?" (?:nie działa|nie dziala|się nie wczytuje|sie nie wczytuje|nie chce się wczytać|nie chce sie wczytac)":"";
   Matcher m=Pattern.compile("(?iu)"+LEADS[i]+PATH+tail+"[?!]?").matcher(t);
   if(m.matches()){
    String p=m.group(1);for(String part:p.split("/",-1))if(part.isEmpty()||part.startsWith(".")||part.toLowerCase(Locale.ROOT).matches(".*(?:secret|credential|password|token|private_key).*"))return null;
    return p;
   }
  }
  return null;
 }
 static String report(String path,String source)throws Exception{
  if(source.length()>80000)throw new IllegalArgumentException("limit");
  StringBuilder b=new StringBuilder("Diagnoza lokalna jednego pliku (bez uruchamiania).");
  String ext=path.substring(path.lastIndexOf('.')+1).toLowerCase(Locale.ROOT);
  if(ext.equals("json")){
   try{
    StaticCheck051.Json j=new StaticCheck051.Json(source);j.countDuplicates=true;j.parse();
    b.append("\nSkładnia JSON: poprawna. Powtórzone klucze: ").append(j.duplicates).append(".");
    if(j.duplicates>0)b.append("\nProblem: powtórzony klucz może nadpisać wcześniejsze ustawienie. Sprawdź wartości ręcznie przed poprawką.");
    else b.append("\nNie wykryłem problemu ze składnią ani powtórzonymi kluczami; przyczyna może być w ustawieniach lub kodzie odczytującym.");
   }catch(java.io.IOException e){
    Matcher m=Pattern.compile("wiersz (\\d+), kolumna (\\d+)").matcher(e.getMessage());
    if(m.find())b.append("\nBłąd składni JSON: wiersz ").append(m.group(1)).append(", kolumna ").append(m.group(2)).append(". Zacznij od poprawienia składni; powtórzeń nie potwierdziłem.");
    else b.append("\nNieprawidłowa lub zbyt złożona składnia JSON; powtórzeń nie potwierdziłem.");
   }
  }else if(ext.equals("gd")){
   String prob=GdscriptGuard049.issue(source);
   b.append("\nOgraniczona kontrola GDScript: ").append(prob==null?"nie wykryto obsługiwanych typowych błędów.":"rozpoznano typowy błąd.");
   if(prob!=null)b.append("\nNastępny krok: sprawdź deklaracje zmiennych i typy operandów.");
   try{String line=DuplicateFunc055.report(source).split("\\n",2)[0];b.append("\n").append(line);if(!line.startsWith("Powtórzone nazwy funkcji najwyższego poziomu: 0."))b.append("\nSprawdź powtórzone deklaracje przed uruchomieniem Godot.");}
   catch(Exception e){b.append("\nNie potwierdziłem powtórzonych deklaracji.");}
   b.append("\nTo nie jest pełny parser Godot; uruchomienie może ujawnić dalsze błędy.");
  }else if(ext.equals("py"))b.append("\nTelefon nie ma pełnego parsera Python. Składnia i działanie niepotwierdzone; użyj testu CI lub wersji Windows.");
  else throw new IllegalArgumentException("format");
  try{b.append("\n").append(CredentialCheck055.report(source).split("\\n",2)[0]);}
  catch(Exception e){b.append("\nKontrola danych dostępowych: niepotwierdzona.");}
  return b.append("\nTylko rozpoznane kontrole, nie diagnoza działania całej aplikacji. Nie wyświetlam wartości, nie wysyłam ani nie zmieniam pliku.").toString();
 }
}
