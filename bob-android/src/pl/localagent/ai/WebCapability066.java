package pl.localagent.ai;
import java.util.*;
import java.util.regex.*;
import java.net.URI;
import org.json.*;
/** Capability and evidence from existing app actions, never LLM self-report. */
final class WebCapability066{
 static final String BASE="Mogę odczytywać publiczne strony HTTPS i wyszukiwać informacje w internecie. Mam wbudowane wyszukiwanie ogólne oraz dostęp do publicznych wyników Wikipedii, GitHuba i Stack Overflow. Gdy wyszukiwarka lub strona nie odpowiada, mówię o tym wprost; nie oznacza to braku samej funkcji. Nie sprawdziłem teraz połączenia. Podaj temat, który chcesz sprawdzić.";
 static final String CORRECT="Rozumiem, że kwestionujesz poprzednią odpowiedź o internecie. Sprawdzam rzeczywiste możliwości aplikacji, nie odpowiedź modelu. ";
 static final String TOPIC="Co mam wyszukać w internecie? Podaj publiczny temat. Nie wysłałem jeszcze żadnego zapytania.";
 static final String OK="We wcześniejszym wyniku zachowano rzeczywisty odczyt publicznej strony. Nie odświeżałem go teraz.";
 static final String FAIL="We wcześniejszym wyniku nie mam potwierdzonego odczytu strony. To nie dowód, że funkcja internetu jest niedostępna.";
 static final String LIST="Wcześniejszy wynik zawierał listę linków, ale sama lista nie potwierdza odczytu stron.";
 static final Pattern Q=Pattern.compile("^(?:(?:bob|a|to|wiec|czy|naprawde|prosze)\\s*[,]?\\s+)*(?:(?:(?:samodzielnie|sam|w ogole|nie) )?(?:mozesz|potrafisz|umiesz|jestes w stanie|dasz rade)(?: (?:sam|samodzielnie|bezposrednio|mi))? (?:korzystac z (?:internetu|sieci|przegladarki(?: internetowej)?)|(?:wyszukiwac|szukac|znajdowac|poszukiwac)(?: informacji| odpowiedzi)? (?:w internecie|w sieci|online)|(?:przeszukiwac|przegladac|przeszukac|przejrzec) (?:internet|siec|strony(?: internetowe)?)|(?:otwierac|otworzyc|czytac|odczytywac) (?:(?:publiczne )?strony(?: internetowe)?|(?:publicznych )?stron(?: internetowych)?)|wejsc na strony(?: internetowe)?|sprawdzac informacje w internecie)|masz (?:dostep do (?:internetu|sieci)|(?:wlasna|swoja) przegladarke(?: internetowa)?)|jestes polaczony z internetem|korzystasz z internetu|dziala(?: ci| u ciebie)? (?:internet|wyszukiwarka|przegladarka))(?: teraz| w tej chwili)?$");
 static final Pattern DISSENT=Pattern.compile("^(?:(?:nie|ale|przeciez)[ ,]+)?(?:jestes w bledzie|mylisz sie|to nieprawda|to nie jest prawda|nie masz racji|to blad|zle odpowiedziales|nie o to chodzilo|sprawdz jeszcze raz czy masz taka funkcje)$");
 static String request(String text){
  if(text==null||text.length()>200)return null;String t=NaturalChat.fold(text).replaceAll("\\s+"," ").replaceFirst("[ .!?]+$","");
  if(Q.matcher(t).matches()||"help".equals(PublicWeb.intent(text)))return "help";
  if(DISSENT.matcher(t).matches())return "dissent";
  if(t.matches("^(?:prosze )?(?:przeszukaj|przejrzyj) (?:internet|siec)$"))return "topic";
  return null;
 }
 static String lastUser(JSONArray h){
  JSONObject last=h.optJSONObject(h.length()-1),before=h.optJSONObject(h.length()-2);
  if(last==null||before==null||last.optBoolean("context_reset")||before.optBoolean("context_reset")||!"assistant".equals(last.optString("role"))||!"user".equals(before.optString("role")))return null;
  return before.optString("content",null);
 }
 static boolean relevant(JSONArray h,JSONObject a){return a!=null&&"web_capability066".equals(a.optString("kind"))||"help".equals(request(lastUser(h)));}
 static String evidence(JSONArray h,JSONObject a){
  String k=a==null?"":a.optString("kind");
  if(k.equals("web_capability066")){String state=a.optString("web_evidence066");return Arrays.asList("ok","fail","list","unknown").contains(state)?state:"unknown";}
  if(k.equals("research"))return SourceLinks053.verified(a).isEmpty()?"fail":"ok";
  if(k.equals("web")){
   try{PublicWeb.validate(new URI(a.getString("url")));JSONArray ex=a.optJSONArray("excerpts");if(ex!=null)for(int i=0;i<Math.min(128,ex.length());i++)if(ex.opt(i) instanceof String&&!ex.optString(i).trim().isEmpty())return "ok";}catch(Exception ignored){}
   return "fail";
  }
  if(k.equals("search")){JSONArray links=a.optJSONArray("links");return links!=null&&links.length()>0?"list":"fail";}
  String prior=lastUser(h);if(prior!=null&&("read".equals(PublicWeb.intent(prior))||PublicSearchPolicy.queryFromText(prior)!=null||ResearchPolicy.explicitReadQuery(prior)!=null))return "fail";
  return "unknown";
 }
 static String answer(String cmd,String state){if(cmd.equals("topic"))return TOPIC;return (cmd.equals("dissent")?CORRECT:"")+BASE+(state.equals("ok")?" "+OK:state.equals("fail")?" "+FAIL:state.equals("list")?" "+LIST:"");}
}
