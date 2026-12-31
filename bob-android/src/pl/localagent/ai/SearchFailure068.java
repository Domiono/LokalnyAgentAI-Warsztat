package pl.localagent.ai;
import java.io.IOException;
import java.util.*;
import java.util.regex.*;
/** Known public provider labels and bounded sanitized failure reasons, no server text. */
final class SearchFailure068 extends IOException {
 final String report;
 SearchFailure068(List<String> attempts){super("Nie uzyskałem wyników ogólnych ani z dostępnych wybranych źródeł publicznych. "+report(attempts));report=report(attempts);}
 private static String report(List<String> a){return "Próby publicznych wyszukiwarek: "+String.join("; ",a.subList(0,Math.min(3,a.size())))+". Nie odczytałem treści żadnego źródła. Spróbuj później lub podaj publiczny adres HTTPS do odczytu.";}
 static String entry(String provider,Exception e){
  String name="general".equals(provider)?"DuckDuckGo":"wiki".equals(provider)?"polska Wikipedia":"publiczne repozytoria GitHub";
  String msg=e.getMessage(),reason=PublicWeb.issue(e);
  if("Wyszukiwarka wymaga dodatkowego sprawdzenia. Nie omijam go.".equals(msg))reason="dodatkowe sprawdzenie (nie omijam)";
  else if(Arrays.asList("Nie znaleziono publicznych wyników w dostępnym formacie.","Brak publicznych wyników w tym źródle.","Brak wyników.").contains(msg))reason="brak bezpiecznych wyników";
  else if(msg!=null){Matcher m=Pattern.compile("^(?:(?:Wyszukiwarka zwróciła|Publiczne źródło zwróciło) )?HTTP ([1-5][0-9]{2})\\.(?: Nie omijam ograniczeń strony\\.)?$").matcher(msg);if(m.matches())reason="HTTP "+m.group(1);}
  return name+" — "+reason;
 }
}
