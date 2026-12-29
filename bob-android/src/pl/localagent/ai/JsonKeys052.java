package pl.localagent.ai;
import java.util.regex.*;
import java.util.Locale;
final class JsonKeys052{
 static String requested(String text){
  Matcher m=Pattern.compile("(?iu)(?:sprawdź|sprawdz|znajdź|znajdz)\\s+(?:powtarzające się klucze|powtarzajace sie klucze|duplikaty kluczy)\\s+(?:w\\s+)?(?:pliku\\s+)?([^\\r\\n]+?)[?!]?").matcher(text.trim());
  if(!m.matches())return null;String p=m.group(1).trim().replaceFirst("^[\\x22\\x27]","").replaceFirst("[\\x22\\x27]$","");return p.toLowerCase(Locale.ROOT).endsWith(".json")?p:null;
 }
 static String check(String source){
  try{StaticCheck051.Json json=new StaticCheck051.Json(source);json.countDuplicates=true;json.parse();return "Powtórzone klucze w tych samych obiektach JSON: "+json.duplicates+"."+(json.duplicates>0?" Odczytniki mogą zachować tylko ostatnią wartość.":"");}
  catch(Exception e){return "Nieprawidłowa lub zbyt złożona składnia JSON; wynik powtórzeń niepotwierdzony.";}
 }
}
