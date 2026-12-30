package pl.localagent.ai;
import java.nio.*;
import java.nio.charset.*;
import java.util.regex.*;
final class TextEncoding056{
 static String request(String text){Matcher m=Pattern.compile("(?iu)(?:sprawdź|sprawdz|pokaż|pokaz)\\s+(?:kodowanie|zakończenia\\s+wierszy|zakonczenia\\s+wierszy)\\s+(?:w\\s+)?pliku\\s+([A-Za-z0-9_./-]{1,160}\\.(?:txt|json|gd|py|js|ts|md|html|css|yaml|yml|toml|java|kt|cpp|h|c|cs))[?!]?").matcher(text.trim());return m.matches()?m.group(1):null;}
 static boolean starts(byte[] raw,int... bytes){if(raw.length<bytes.length)return false;for(int i=0;i<bytes.length;i++)if((raw[i]&255)!=bytes[i])return false;return true;}
 static String report(byte[] raw)throws Exception{
  if(raw.length>80000)throw new IllegalArgumentException("limit");
  if(starts(raw,255,254,0,0)||starts(raw,0,0,254,255))return "Rozpoznano BOM UTF-32; ten format nie jest obsługiwany w tej kontroli. Niczego nie zmieniłem.";
  Charset cs=StandardCharsets.UTF_8;int skip=0;String label="UTF-8 bez BOM";
  if(starts(raw,239,187,191)){skip=3;label="UTF-8 z BOM";}
  else if(starts(raw,255,254)){skip=2;cs=StandardCharsets.UTF_16LE;label="UTF-16 LE z BOM";}
  else if(starts(raw,254,255)){skip=2;cs=StandardCharsets.UTF_16BE;label="UTF-16 BE z BOM";}
  String s;
  try{s=cs.newDecoder().decode(ByteBuffer.wrap(raw,skip,raw.length-skip)).toString();}
  catch(CharacterCodingException e){return "Nie potwierdziłem poprawnego "+label+". Nie zgaduję innego kodowania. Niczego nie zmieniłem.";}
  if(s.indexOf(0)>=0)return "Wykryto znak NUL; plik może być binarny lub w innym kodowaniu. Nie potwierdziłem tekstu. Niczego nie zmieniłem.";
  int crlf=0,lf=0,cr=0;
  for(int i=0;i<s.length();i++){char c=s.charAt(i);if(c=='\r'){if(i+1<s.length()&&s.charAt(i+1)=='\n'){crlf++;i++;}else cr++;}else if(c=='\n')lf++;}
  boolean mix=(crlf>0?1:0)+(lf>0?1:0)+(cr>0?1:0)>1;
  return "Kodowanie: "+label+" (poprawne dekodowanie; ASCII to podzbiór UTF-8).\nZakończenia wierszy: CRLF "+crlf+", LF "+lf+", CR "+cr+"."+(mix?" Mieszane zakończenia wierszy mogą powodować niepotrzebne zmiany w Git.":"")+(!s.isEmpty()&&!s.endsWith("\r")&&!s.endsWith("\n")?"\nOstatni wiersz nie ma zakończenia.":"")+"\nOdczyt bajtów lokalnie, bez wyświetlania treści, zmiany lub wysyłania pliku.";
 }
}
