package pl.localagent.ai;
import java.io.IOException;
import java.util.Locale;
import java.util.regex.*;
/** Strict bounded JSON scanner and narrow GDScript guard. No source execution. */
final class StaticCheck051{
 static String requested(String text){
  Matcher m=Pattern.compile("(?iu)(?:proszę\\s+|prosze\\s+)?(?:sprawdź|sprawdz|zweryfikuj)\\s+(?:składnię|skladnie|błędy składni|bledy skladni)\\s+(?:w\\s+|pliku\\s+)?([^\\r\\n]+)").matcher(text.trim());
  if(!m.matches())return null;
  String p=m.group(1).trim().replaceFirst("[?!]+$","").replaceFirst("^[\\x22\\x27]","").replaceFirst("[\\x22\\x27]$","");
  return p.toLowerCase(Locale.ROOT).matches(".*\\.(?:py|json|gd)$")?p:null;
 }
 static String result(String path,String source){
  String intro=path+": ";String ext=path.toLowerCase(Locale.ROOT);
  if(ext.endsWith(".gd")){
   String issue=GdscriptGuard049.issue(source);return intro+(issue==null?"Nie znalazłem obsługiwanych typowych błędów GDScript.":"Rozpoznany błąd składni: "+issue)+" To ograniczona kontrola, nie pełny parser Godot. Niczego nie uruchamiałem ani nie zapisałem.";
  }
  if(ext.endsWith(".py"))return intro+"Na telefonie nie mam pełnego parsera Python. Dla pełnej kontroli składni użyj wersji Windows albo testu CI. Niczego nie uruchamiałem ani nie zapisałem.";
  if(!ext.endsWith(".json"))return intro+"Nieobsługiwany format.";
  try{new Json(source).parse();return intro+"Składnia poprawna. Nie uruchamiałem kodu ani nie zapisałem zmian.";}
  catch(IOException e){return intro+"Błąd składni JSON: "+e.getMessage()+". Nie uruchamiałem kodu ani nie zapisałem zmian.";}
 }
 static final class Json {
  final String s; int i;
  Json(String s){this.s=s;}
  void fail(String m)throws IOException{int line=1,col=1;for(int k=0;k<Math.min(i,s.length());k++){if(s.charAt(k)=='\n'){line++;col=1;}else col++;}throw new IOException(m+" (wiersz "+line+", kolumna "+col+")");}
  void ws(){while(i<s.length()&&" \t\r\n".indexOf(s.charAt(i))>=0)i++;}
  boolean take(char c){if(i<s.length()&&s.charAt(i)==c){i++;return true;}return false;}
  void require(char c)throws IOException{if(!take(c))fail("Oczekiwano '"+c+"'");}
  void parse()throws IOException{if(s.length()>80000)fail("Plik zbyt duży");value(0);ws();if(i!=s.length())fail("Dodatkowa treść po wartości");}
  void value(int depth)throws IOException{
   if(depth>64)fail("Zbyt głęboka struktura");ws();if(i==s.length())fail("Brak wartości");
   char c=s.charAt(i);if(c=='{'){i++;ws();if(take('}'))return;for(;;){ws();string();ws();require(':');value(depth+1);ws();if(take('}'))return;require(',');}}
   else if(c=='['){i++;ws();if(take(']'))return;for(;;){value(depth+1);ws();if(take(']'))return;require(',');}}
   else if(c=='"')string();
   else if(c=='t')literal("true");else if(c=='f')literal("false");else if(c=='n')literal("null");
   else if(c=='-'||digit(c))number();else fail("Nieprawidłowa wartość");
  }
  void literal(String word)throws IOException{if(!s.startsWith(word,i))fail("Nieprawidłowa wartość");i+=word.length();}
  static boolean digit(char c){return c>='0'&&c<='9';}
  static boolean hex(char c){return digit(c)||(c>='a'&&c<='f')||(c>='A'&&c<='F');}
  void digits()throws IOException{int start=i;while(i<s.length()&&digit(s.charAt(i)))i++;if(i==start)fail("Oczekiwano cyfry");}
  void number()throws IOException{
   take('-');if(i==s.length())fail("Brak liczby");
   if(take('0')){if(i<s.length()&&digit(s.charAt(i)))fail("Nieprawidłowe zero początkowe");}else digits();
   if(take('.'))digits();
   if(take('e')||take('E')){if(!take('+'))take('-');digits();}
  }
  void string()throws IOException{
   require('"');while(i<s.length()){
    char c=s.charAt(i++);if(c=='"')return;if(c<0x20)fail("Niedozwolony znak sterujący w tekście");
    if(c=='\\'){if(i==s.length())fail("Niepełne poprzedzenie");char e=s.charAt(i++);
     if(e=='u'){for(int count=0;count<4;count++){if(i==s.length()||!hex(s.charAt(i)))fail("Nieprawidłowy zapis Unicode");i++;}}
     else if("\"\\/bfnrt".indexOf(e)<0)fail("Nieprawidłowy znak poprzedzenia");
    }
   }fail("Niezamknięty tekst");
  }
 }
}
