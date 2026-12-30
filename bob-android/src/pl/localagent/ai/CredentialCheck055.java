package pl.localagent.ai;
import java.util.regex.*;
final class CredentialCheck055 {
 static String request(String text){Matcher m=Pattern.compile("(?iu)(?:sprawdź|sprawdz)\\s+(?:dane\\s+dostępowe|dane\\s+dostepowe)\\s+w\\s+pliku\\s+([A-Za-z0-9_./-]{1,160}\\.(?:py|gd|js|json|ts))[?!]?").matcher(text.trim());return m.matches()?m.group(1):null;}
 static final Pattern PEM=Pattern.compile("-----BEGIN (?:[A-Z0-9 ]+ )?PRIVATE KEY-----");
 static final Pattern ASSIGN=Pattern.compile("(?i)^\\s*(?:(?:const|let|var)\\s+)?(?:[\"']?)(?:api[_-]?key|access[_-]?token|auth[_-]?token|client[_-]?secret|password|passwd|private[_-]?key|secret[_-]?key)(?:[\"']?)\\s*[:=]\\s*([\"'])([^\"'\\r\\n]{1,})\\1\\s*[,;]?\\s*(?:(?:#|//).*)?$");
 static String report(String source){
  if(source.length()>80000)throw new IllegalArgumentException("limit");
  if(source.startsWith("\ufeff"))source=source.substring(1);
  int total=0;StringBuilder rows=new StringBuilder();String[] lines=source.split("\\r\\n|\\r|\\n",-1);
  if(lines.length>5000)throw new IllegalArgumentException("limit");
  for(int n=0;n<lines.length;n++){String line=lines[n],kind=null;
   if(PEM.matcher(line).find())kind="znacznik klucza prywatnego";
   else if(ASSIGN.matcher(line).matches())kind="literał pod nazwą danych dostępowych";
   if(kind!=null&&++total<=12)rows.append("\n• wiersz ").append(n+1).append(": ").append(kind);
  }
  return "Kandydaci jawnych danych dostępowych: "+total+"."+rows+(total>12?"\nLista skrócona do 12.":"")+"\nNie pokazuję wartości. To ograniczone wzorce tekstowe (również przykłady mogą pasować), nie pełny audyt bezpieczeństwa. Niczego nie wysłałem ani nie zmieniłem.";
 }
}
