package pl.localagent.ai;
import java.util.regex.*;
import org.json.*;
/** Same pure typed app intent policy as app_intent069.py. No execution. */
final class AppIntent069{
 static final String KIND="docx_program069",PLAN_KIND="app_intent069";
 static final Pattern LEAD=Pattern.compile("^(?:(?:hej|bob|bobie|a|ale|to|teraz|prosze|no to|dobrze)[ ,]+){0,5}");
 static final Pattern MODAL=Pattern.compile("^(?:(?:czy )?(?:mozesz|moglbys|moglabys|potrafisz|umiesz|dasz rade|jestes w stanie|zechcesz) |czy da sie )");
 static final Pattern PERSON=Pattern.compile("^(?:mi |dla mnie |prosze )");
 static final Pattern APP_HEAD=Pattern.compile("^(?:zrob|zrobic|stworz|stworzyc|utworz|utworzyc|napisz|napisac|przygotuj|przygotowac|zbuduj|zbudowac|wygeneruj|wygenerowac) (?:mi |dla mnie )?(?:(?:program|programik|aplikacje|apke|aplikacje mobilna|mobilna aplikacje|prosty program|prosta aplikacje|prosta apke|aplikacje offline|czytnik)|(?:prosty )?czytnik)\\b");
 static final Pattern DOCX_CREATE=Pattern.compile("(?:zrob|zrobic|stworz|stworzyc|utworz|utworzyc|napisz|napisac|przygotuj|przygotowac|zbuduj|zbudowac|wygeneruj|wygenerowac) (?:mi |dla mnie )?(?:(?:(?:program|programik|aplikacje|apke|aplikacje mobilna|mobilna aplikacje|prosty program|prosta aplikacje|prosta apke|aplikacje offline|czytnik) (?:(?:do |ktory |ktora )?(?:odczytu(?: tekstu z)?|czytania(?: tekstu z)?|otwierania|przegladania|wyswietlania(?: tekstu z)?|odczytywania|czytac|otwierac|odczytywac|wyswietlac|odczytuje|czyta|otwiera|wyswietla(?: tekst z)?|pozwala czytac|bedzie czytal|bedzie odczytywal) (?:(?:plik(?:ow|i|u)?|dokument(?:ow|y|u)?) (?:word )?\\.?docx|\\.?docx(?: word)?)|(?:czytnik|przegladarka) (?:(?:plik(?:ow|i|u)?|dokument(?:ow|y|u)?) (?:word )?\\.?docx|\\.?docx(?: word)?))|(?:prosty )?czytnik (?:(?:plik(?:ow|i|u)?|dokument(?:ow|y|u)?) (?:word )?\\.?docx|\\.?docx(?: word)?)) (?:na androida|na androidzie|dla androida|pod androida|na android|na telefon z androidem|na smartfon z androidem|na urzadzenie z androidem)|(?:program|programik|aplikacje|apke|aplikacje mobilna|mobilna aplikacje|prosty program|prosta aplikacje|prosta apke|aplikacje offline|czytnik) (?:na androida|na androidzie|dla androida|pod androida|na android|na telefon z androidem|na smartfon z androidem|na urzadzenie z androidem) (?:(?:do |ktory |ktora )?(?:odczytu(?: tekstu z)?|czytania(?: tekstu z)?|otwierania|przegladania|wyswietlania(?: tekstu z)?|odczytywania|czytac|otwierac|odczytywac|wyswietlac|odczytuje|czyta|otwiera|wyswietla(?: tekst z)?|pozwala czytac|bedzie czytal|bedzie odczytywal) (?:(?:plik(?:ow|i|u)?|dokument(?:ow|y|u)?) (?:word )?\\.?docx|\\.?docx(?: word)?)|(?:czytnik|przegladarka) (?:(?:plik(?:ow|i|u)?|dokument(?:ow|y|u)?) (?:word )?\\.?docx|\\.?docx(?: word)?)))(?: (?:lokalnie|offline|bez internetu))?");
 static final Pattern DOCX_PACKAGE=Pattern.compile("(?:zrob|zrobic|stworz|stworzyc|utworz|utworzyc|napisz|napisac|przygotuj|przygotowac|zbuduj|zbudowac|wygeneruj|wygenerowac) (?:mi |dla mnie )?(?:apk|plik apk|instalator apk) (?:z|dla|do) (?:(?:(?:program|programik|aplikacje|apke|aplikacje mobilna|mobilna aplikacje|prosty program|prosta aplikacje|prosta apke|aplikacje offline|czytnik) )(?:(?:do |ktory |ktora )?(?:odczytu(?: tekstu z)?|czytania(?: tekstu z)?|otwierania|przegladania|wyswietlania(?: tekstu z)?|odczytywania|czytac|otwierac|odczytywac|wyswietlac|odczytuje|czyta|otwiera|wyswietla(?: tekst z)?|pozwala czytac|bedzie czytal|bedzie odczytywal) (?:(?:plik(?:ow|i|u)?|dokument(?:ow|y|u)?) (?:word )?\\.?docx|\\.?docx(?: word)?)|(?:czytnik|przegladarka) (?:(?:plik(?:ow|i|u)?|dokument(?:ow|y|u)?) (?:word )?\\.?docx|\\.?docx(?: word)?))|(?:czytnika|czytnik) (?:(?:plik(?:ow|i|u)?|dokument(?:ow|y|u)?) (?:word )?\\.?docx|\\.?docx(?: word)?)|(?:(?:do |ktory |ktora )?(?:odczytu(?: tekstu z)?|czytania(?: tekstu z)?|otwierania|przegladania|wyswietlania(?: tekstu z)?|odczytywania|czytac|otwierac|odczytywac|wyswietlac|odczytuje|czyta|otwiera|wyswietla(?: tekst z)?|pozwala czytac|bedzie czytal|bedzie odczytywal) (?:(?:plik(?:ow|i|u)?|dokument(?:ow|y|u)?) (?:word )?\\.?docx|\\.?docx(?: word)?)|(?:czytnik|przegladarka) (?:(?:plik(?:ow|i|u)?|dokument(?:ow|y|u)?) (?:word )?\\.?docx|\\.?docx(?: word)?)))(?: (?:na androida|na androidzie|dla androida|pod androida|na android|na telefon z androidem|na smartfon z androidem|na urzadzenie z androidem))?(?: (?:lokalnie|offline|bez internetu))?");
 static final Pattern BUILD=Pattern.compile("(?:przygotuj|przygotowac|zbuduj|zbudowac|skompiluj|skompilowac|wygeneruj|wygenerowac|zrob|zrobic|utworz|utworzyc|spakuj|spakowac) (?:mi |dla mnie )?(?:(?:gotow[ey] )?(?:plik )?apk|instalator apk)(?: (?:tej aplikacji|tego programu|z tego programu|z tej aplikacji|z tych zrodel|do tego programu|dla tej aplikacji|na androida|lokalnie))?");
 static final Pattern APK_CAP=Pattern.compile("(?:czy )?(?:apk (?:jest|bedzie) (?:gotow[ey]|mozliwe)|czy jest gotow[ey] apk|czy powstalo apk|czy to juz apk|czy to jest apk|czy masz apk|masz(?: juz)? apk)");
 static final Pattern TEST=Pattern.compile("(?:sprawdz|sprawdzic|przetestuj|przetestowac|zweryfikuj|zweryfikowac) (?:czy (?:to|ten program|ta aplikacja) dziala|(?:ten |ta )?(?:program|aplikacje|apke|apk|zrodla)|jego dzialanie|jej dzialanie)(?: (?:lokalnie|na androidzie))?");
 static final Pattern TEST_Q=Pattern.compile("(?:czy )?(?:ten program|ta aplikacja|to|apk) (?:juz )?(?:dziala|jest przetestowan[eya]|byl[ao]? testowan[eya])(?: na androidzie)?");
 static final Pattern INSTALL=Pattern.compile("(?:zainstaluj|zainstalowac|zainstalujesz|uruchom|uruchomic|uruchomisz|wgraj|wgrac) (?:mi |dla mnie )?(?:ten program|ta aplikacje|te aplikacje|apke|apk|instalator)(?: (?:na telefonie|na androidzie|u mnie))?");
 static final Pattern USER_INSTALL=Pattern.compile("(?:czy )?(?:moge|bede mogl|jak mam|jak moge) (?:zainstalowac|uruchomic|wgrac) (?:to|ten program|te aplikacje|ta aplikacje|apk)(?: na (?:telefonie|androidzie))?");
 static final Pattern SOURCE_CAP=Pattern.compile("(?:tworzyc|robic|pisac|przygotowywac|budowac|generowac|tworzyc nowe|przygotowac|zbudowac|stworzyc) (?:programy|aplikacje|apki|pliki apk|apk|instalatory apk)(?: (?:android|na androida|na androidzie|dla androida|pod androida|na telefon z androidem))?");
 static final Pattern PLATFORM_CUE=Pattern.compile("\\b(?:android\\w*|apk|apke na telefon)\\b");
 static final Pattern APK_CUE=Pattern.compile("\\bapk\\b");
 static final Pattern MIXED=Pattern.compile("\\b(?:wyslij\\w*|przeslij\\w*|udostepnij\\w*|opublikuj\\w*|wrzuc\\w*|github\\w*|nadpisz\\w*|usun\\w*|skasuj\\w*|zainstaluj\\w*|zainstalowac|wgraj\\w*|wykonaj\\w*|uruchom\\w*|pobierz\\w*)\\b");
 static final Pattern PATH=Pattern.compile("[/\\\\]|\\b[A-Za-z]:|\\.[a-z0-9]{1,6}\\b",Pattern.CASE_INSENSITIVE);
 static final Pattern SOURCE=Pattern.compile("(?:przygotuj|przygotowac|zrob|zrobic|daj|dostarczyc|zapisz|pobierz) (?:mi )?(?:kod zrodlowy|zrodla|pliki zrodlowe|projekt zrodlowy)(?: (?:tej aplikacji|tego programu))?");
 static final String MISSING="Najpierw ustalmy, o którą aplikację chodzi. Utworzenie źródeł, zbudowanie APK i zainstalowanie aplikacji to trzy różne czynności. Nie przygotowałem ani nie instalowałem jeszcze APK.";
 static final String OTHER="Rozumiem, że chcesz nową aplikację na Androida. Nie mam potwierdzonego generatora gotowego APK dla tej funkcji. Mogę przygotować prosty czytnik tekstu DOCX, formularz danych z lokalnym zapisem, CSV i opcjonalnym obliczanym polem, kalkulator z Twoim wzorem lub minutnik i stoper z Twoimi czasami; do innej aplikacji potrzebuję dokładnego zakresu i odpowiedniego narzędzia. Niczego nie zbudowałem ani nie zainstalowałem.";
 static final String HOLD="Rozdzielmy przygotowanie programu od innych działań. Nie uruchamiam instalacji, publikacji, pobierania narzędzi ani zmian istniejących plików przez to polecenie. Niczego teraz nie zbudowałem.";
 static final String NO_INSTALL="Przygotowanie APK to nie to samo co zainstalowanie aplikacji. Nie instaluję jej automatycznie na Twoim urządzeniu.";
 static final String BAD_PRIOR="Nie potwierdziłem poprzednich źródeł lub artefaktu APK. Poproś o utworzenie programu ponownie; nie będę zgadywać ani instalować.";
 static final String SOURCE_TEST="Ponownie potwierdziłem zapisany projekt źródłowy i jego zakres. To nie jest test uruchomienia aplikacji na Androidzie; nie zbudowałem ani nie zainstalowałem APK.";
 static final String APK_TEST="Ponownie potwierdziłem zapisane źródła i artefakt podpisanego APK. To dowód przygotowania pakietu, nie test działania aplikacji na telefonie. Nie instalowałem jej.";
 static final String SOURCE_INSTALL="Przygotowanie APK to nie to samo co zainstalowanie aplikacji. Nie instaluję jej automatycznie na Twoim urządzeniu. Na razie dostępny jest projekt źródłowy, nie gotowy instalator.";
 static final String APK_INSTALL="Przygotowanie APK to nie to samo co zainstalowanie aplikacji. Nie instaluję jej automatycznie na Twoim urządzeniu. Dostępny jest potwierdzony APK do pobrania. Nie zweryfikowałem działania aplikacji na Twoim telefonie.";
 static final String NO_ARTIFACT="Nie powstały jeszcze potwierdzone źródła ani APK; nie twierdzę, że aplikacja została przetestowana lub zainstalowana.";

 static final Pattern PERSON_AFTER=Pattern.compile("^(?:zrob|zrobic|stworz|stworzyc|utworz|utworzyc|napisz|napisac|przygotuj|przygotowac|zbuduj|zbudowac|wygeneruj|wygenerowac) (?:mi|dla mnie)\\b");
 static final Pattern APK_HEAD=Pattern.compile("^(?:zrob|zrobic|stworz|stworzyc|utworz|utworzyc|napisz|napisac|przygotuj|przygotowac|zbuduj|zbudowac|wygeneruj|wygenerowac) (?:mi |dla mnie )?(?:plik )?apk\\b");
 static final Pattern EXTRA=Pattern.compile("[,;]|\\b(?:i|oraz|potem|nastepnie)\\b");
 static boolean match(Pattern p,String s){return p.matcher(s).matches();}
 static boolean find(Pattern p,String s){return p.matcher(s).find();}
 static boolean prefix(Pattern p,String s){return p.matcher(s).lookingAt();}
 static boolean active(JSONObject a){
   return a!=null&&a.length()==4&&KIND.equals(a.optString("kind"))&&("source_ready".equals(a.optString("build_state"))||"apk_ready".equals(a.optString("build_state")))&&a.optString("source_sha").matches("[a-f0-9]{64}")&&a.optString("archive_sha").matches("[a-f0-9]{64}");
 }
 static JSONObject plan(boolean supported)throws JSONException{return new JSONObject().put("kind",PLAN_KIND).put("app",supported?"docx_text_viewer":"unsupported").put("phase","information_only");}
 static boolean planIs(JSONObject a,boolean supported){return a!=null&&a.length()==3&&PLAN_KIND.equals(a.optString("kind"))&&(supported?"docx_text_viewer":"unsupported").equals(a.optString("app"))&&"information_only".equals(a.optString("phase"));}
 static boolean secret(String text){return PersonalMemory.sensitive(text)||!ProjectReadPolicy.scrub(text).equals(text);}
 static String safeText(String text){return secret(text)?"[Pominięto prywatny zakres aplikacji]":text;}
 static String classify(String text,JSONObject prior){return classify(text,prior,false);}
 static String classify(String text,JSONObject prior,boolean verifiedProgram){
  if(text==null||text.trim().isEmpty()||text.length()>400)return null;
  String t=NaturalChat.fold(text).replaceAll("[\\p{Z}\\s]+"," ").replaceAll("[ .!?]+$","");
  t=LEAD.matcher(t).replaceFirst("");
  Matcher m=MODAL.matcher(t);boolean modal=m.lookingAt();String body=modal?t.substring(m.end()):t;
  boolean personal=prefix(PERSON,body);body=PERSON.matcher(body).replaceFirst("");
  personal=personal||prefix(PERSON_AFTER,body);
  boolean active=active(prior)||verifiedProgram,planned=planIs(prior,true),unhandled=planIs(prior,false),scope=active||planned,contextual=scope||unhandled;
  if(contextual&&(match(USER_INSTALL,body)||match(INSTALL,body)))return "install_info";
  if(contextual&&(match(TEST,body)||match(TEST_Q,body)))return "test";
  if(match(APK_CAP,t))return scope?"build_info":unhandled?"other":"generic_info";
  if(modal&&match(SOURCE_CAP,body)&&(find(PLATFORM_CUE,body)||find(APK_CUE,body)))return scope?"build_info":unhandled?"other":"generic_info";
  if(match(BUILD,body)){if(scope)return modal&&!personal?"build_info":active?"build":"create_build";if(unhandled)return "other";return modal&&!personal?"generic_info":"missing";}
  if(contextual&&match(SOURCE,body))return active?"status":planned&&modal&&!personal?"docx_info":planned?"create":"other";
  String appBody=CapabilityLiteral073.resolve(body,new Pattern[]{DOCX_CREATE,DOCX_PACKAGE},java.util.Collections.singleton("docx"),CapabilityLiteral073.FORMATS);
  if(match(DOCX_CREATE,appBody)||match(DOCX_PACKAGE,appBody)){
    if(secret(text))return "hold";
    if(modal&&!personal)return "docx_info";
    return match(DOCX_PACKAGE,appBody)?"create_build":"create";
  }
  if(prefix(APP_HEAD,body)&&find(PLATFORM_CUE,body)||prefix(APK_HEAD,body)&&find(MIXED,body)||contextual&&prefix(TEST,body)){
    if(secret(text)||find(MIXED,body)||find(EXTRA,body))return "hold";
    if(find(PATH,body.replaceAll("\\b\\.?docx\\b","docx")))return null;
    return "other";
  }
  return null;
 }
}
