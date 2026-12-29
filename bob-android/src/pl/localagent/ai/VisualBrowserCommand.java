package pl.localagent.ai;
import java.util.regex.*;
/** Explicit visual browser requests in Polish. No model or remote call. */
final class VisualBrowserCommand {
 private static final Pattern OPEN=Pattern.compile("(?iu)^(?:(?:proszę|prosze)\\s+)?(?:(?:czy )?(?:możesz|mozesz)\\s+)?(?:otwórz|otworz|włącz|wlacz|uruchom|pokaż|pokaz)\\s+(?:mi\\s+)?(?:własną\\s+|wlasna\\s+)?przegl[ąa]dark[ęe](?:\\s+boba)?(?:\\s+(?:i\\s+)?(?:otwórz|otworz|wejdź na|wejdz na)\\s+(.+)|\\s+((?:https?://|[a-z0-9.-]+\\.[a-z]{2,}).+?))?[ .!?]*$");
 private static final Pattern PAGE=Pattern.compile("(?iu)^(?:(?:proszę|prosze)\\s+)?(?:otwórz|otworz|pokaż|pokaz|wejdź na|wejdz na)\\s+(?:mi\\s+)?(?:stronę\\s+|strone\\s+)?(.+?)\\s+w\\s+przegl[ąa]darce(?:\\s+boba)?[.!?]*$");
 private static final Pattern SEARCH=Pattern.compile("(?iu)^(?:(?:proszę|prosze)\\s+)?(?:wyszukaj|poszukaj|znajdź|znajdz|szukaj)\\s+(?:mi\\s+)?(.+?)\\s+w\\s+przegl[ąa]darce(?:\\s+boba)?[.!?]*$");
 static String target(String text)throws Exception{
  if(text==null)return null;Matcher m=OPEN.matcher(text.trim());
  if(m.matches()){String address=m.group(1)!=null?m.group(1):m.group(2);return address==null?"":VisualWebPolicy.validate(BrowserPolicy.address(address.trim())).toString();}
  m=PAGE.matcher(text.trim());if(m.matches())return VisualWebPolicy.validate(BrowserPolicy.address(m.group(1).trim())).toString();
  m=SEARCH.matcher(text.trim());if(m.matches())return VisualWebPolicy.search(m.group(1).trim());return null;
 }
}
