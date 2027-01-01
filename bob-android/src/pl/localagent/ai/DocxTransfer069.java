package pl.localagent.ai;
import java.util.*;
import java.util.regex.*;
import java.io.*;
import org.json.*;
/** Exact local DOCX source-transfer guidance and optional read-only registration.
 * No dispatch, upload, remote plan execution or creative journal mutation. */
final class DocxTransfer069{
 static final String KIND="docx_transfer069";
 static final String REPO="domiono/lokalnyagentai-warsztat";
 static final String REF="bob/pracus-0.69";
 static final String WORKFLOW=".github/workflows/bob-docx-workshop069.yml";
 static final String WORKFLOW_NAME="Bob 0.69 offline DOCX viewer build workshop";
 static final String WORKFLOW_SHA="b5d97ca06d5587f7dbd56d40dd6be94449d9e586bf69e50a09f4ba63deed33ea";
 static final String TOP="Zapisz ZIP źródeł i skopiuj go przez kabel na komputer. W Bob AI na Windows napisz: „Wczytaj ZIP czytnika DOCX z telefonu i przygotuj APK”, a następnie wybierz ten ZIP. Jeśli komputer ma skonfigurowane Android SDK i JDK, Bob spróbuje zbudować APK lokalnie. Gdy pojawi się „Pobierz APK czytnika”, pobierz plik i skopiuj go na telefon. Tam sam zdecydujesz, czy otworzyć plik w instalatorze systemu. Niczego nie przesyłam do internetu ani nie instaluję.";
 static final String MISSING="Najpierw przygotuj źródła czytnika DOCX w rozmowie. Nie ma jeszcze potwierdzonego ZIP do przeniesienia.";
 static final String PICK="Wybierz zapisany ZIP czytnika DOCX z telefonu. Sprawdzę dokładne bajty ze wzorcem Boba, nie uruchomię żadnego obcego projektu ani pliku DOCX.";
 static final String WRONG="Nie potwierdziłem identycznych źródeł czytnika. Wybierz oryginalny ZIP zapisany z Boba; nie uruchomiłem plików ani kompilacji.";
 static final String LOADED="Wczytałem i potwierdziłem identyczny ZIP źródeł czytnika DOCX z telefonu. Projekt źródłowy jest gotowy. Napisz „Przygotuj APK”, aby spróbować lokalnej kompilacji SDK/JDK. Nie instalowałem aplikacji.";
 static final String NO_REPO="Nie mam potwierdzonego dostępu do dedykowanego publicznego warsztatu Domiono/LokalnyAgentAI-Warsztat. Nie uruchamiam obcego workflow ani nie wysyłam źródeł.";
 static final String NOT_REGISTERED="Nie potwierdziłem zarejestrowanego, aktywnego workflow czytnika na domyślnej gałęzi repozytorium GitHub. Nie uruchamiam kompilacji z gałęzi, która może nie być dostępna przez workflow_dispatch.";
 static final String UNVERIFIED="Nie potwierdziłem dokładnego workflow lub wskazanej gałęzi. Nie uruchamiam kompilacji i nie ponawiam zlecenia.";
 static final String READY_HOLD="GitHub potwierdził publiczne repozytorium oraz zgodny, aktywny workflow na domyślnej i wskazanej gałęzi. To kontrola dostępności, nie zatwierdzony niezmienny cel kompilacji. Nie uruchomiłem zadania Actions ani nie wysłałem żadnego dokumentu.";
 static final String SRC_INFO="Na tym telefonie mogę przygotować i zapisać źródła. Import do kompilacji wykonaj w Bobie na Windows. Zapisz ZIP źródeł i skopiuj go przez kabel na komputer. W Bob AI na Windows napisz: „Wczytaj ZIP czytnika DOCX z telefonu i przygotuj APK”, a następnie wybierz ten ZIP. Jeśli komputer ma skonfigurowane Android SDK i JDK, Bob spróbuje zbudować APK lokalnie. Gdy pojawi się „Pobierz APK czytnika”, pobierz plik i skopiuj go na telefon. Tam sam zdecydujesz, czy otworzyć plik w instalatorze systemu. Niczego nie przesyłam do internetu ani nie instaluję.";
 static final String NO_RUN="Nie ma potwierdzonego zlecenia kompilacji APK tego czytnika w warsztacie. Nie pobieram przypadkowych artefaktów i nie ponawiam zadania.";
 static final String MIXED="Nie wykonuję mieszanego polecenia: wybierz lokalny transfer albo sprawdzenie warsztatu bez wysyłania, instalacji, publikacji i innych działań. Niczego nie uruchomiłem.";
 static final Pattern LEAD=Pattern.compile("^(?:(?:bob|a|ale|to|teraz|prosze|no to)[ ,]+){0,4}");
 static final Pattern IMPORT=Pattern.compile("(?:wczytaj|wczytac|importuj|zaimportuj|zaladuj|otworz|przyjmij) (?:mi )?(?:(?:zip|plik zip|zrodla|projekt zrodlowy|projekt) (?:czytnika (?:plikow )?docx|aplikacji czytnika docx)(?: z telefonu| z androida| z poprzedniego telefonu)?|(?:zip|plik zip|zrodla) z telefonu(?: czytnika docx)?)(?: (?:i|a potem) (?:zbuduj|przygotuj|skompiluj) (?:mi )?(?:plik )?apk)?");
 static final Pattern BUILD_SUFFIX=Pattern.compile("(?: i| a potem) (?:zbuduj|przygotuj|skompiluj) (?:mi )?(?:plik )?apk$");
 static final Pattern TRANSFER=Pattern.compile("(?:(?:jak |czy )?(?:moge |mam |mozesz mi |mozesz |dac rade )?)?(?:przenies|przeniesc|przeniose|przeniesiesz|przekaz|przekazac|skopiuj|skopiowac|przekopiuje) (?:ten program|te aplikacje|ta aplikacje|projekt|zrodla|zip|czytnik docx|program|to) (?:na komputer|na windows|do windowsa|na pc|do komputera)(?: lokalnie)?");
 static final Pattern REMOTE=Pattern.compile("(?:(?:czy |jak |sprawdz czy )?(?:mozesz |mozna |dasz rade |potrafisz )?)?(?:zbuduj|zbudowac|przygotuj|przygotowac|skompiluj|skompilowac|sprawdz) (?:mi )?(?:(?:plik )?apk|czytnik docx)(?: (?:tego programu|tej aplikacji))? (?:przez githuba?|w githubie|w warsztacie(?: github)?|za pomoca githuba?)");
 static final Pattern REMOTE_CHECK=Pattern.compile("(?:sprawdz|czy) (?:czy )?(?:warsztat(?: github)?|github) (?:moze zbudowac|moze przygotowac|zbuduje|przygotuje|jest gotowy do zbudowania) (?:apk|czytnik docx)");

 static final Pattern REMOTE_APPROVE=Pattern.compile("(?:zatwierdzam|zatwierdz|potwierdzam|uruchom) (?:(?:(?:zbudowanie|kompilacje|przygotowanie) )?apk (?:przez githuba?|w githubie|w warsztacie(?: github)?)|warsztat apk)");
 static final Pattern REMOTE_STATUS=Pattern.compile("(?:sprawdz|pokaz|pobierz) (?:wynik|status|gotowy apk|apk) (?:(?:kompilacji apk |kompilacji czytnika docx |apk )?(?:z warsztatu(?: github)?|w warsztacie(?: github)?|z githuba?|w githubie))");
 static final Pattern CLAUSE=Pattern.compile("[,;]|\\b(?:i|oraz|potem|nastepnie)\\b");
 static boolean match(Pattern p,String t){return p.matcher(t).matches();}
 static String request(String text,JSONObject prior){
  if(text==null||text.trim().isEmpty()||text.length()>300)return null;
  String t=LEAD.matcher(NaturalChat.fold(text).replaceAll("[\\p{Z}\\s]+"," ").replaceAll("[ .!?]+$","")).replaceFirst("");
  boolean active=AppIntent069.active(prior);
  if(match(IMPORT,t)&&(t.contains("docx")||active))return BUILD_SUFFIX.matcher(t).find()?"import_build":"import";
  if(match(TRANSFER,t)&&(t.contains("docx")||active))return active?"transfer":"missing";
  if((match(REMOTE,t)||match(REMOTE_CHECK,t)||match(REMOTE_APPROVE,t))&&(t.contains("docx")||active))return active?"remote":"missing";
  if(match(REMOTE_STATUS,t)&&(t.contains("docx")||active))return "no_run";
  if(t.contains("docx")||active){Matcher parts=CLAUSE.matcher(t);while(parts.find()){String prefix=t.substring(0,parts.start()).trim();for(Pattern p:Arrays.asList(IMPORT,TRANSFER,REMOTE,REMOTE_CHECK,REMOTE_APPROVE,REMOTE_STATUS))if(match(p,prefix))return "hold";}}
  return null;
 }
 interface ReadOnly{JSONObject get(String suffix)throws Exception;String head(String branch)throws Exception;}
 static boolean workflowAt(ReadOnly reader,String commit)throws Exception{
  if(commit==null||!commit.matches("[a-f0-9]{40}"))return false;
  JSONObject o=reader.get("/contents/"+WORKFLOW+"?ref="+commit);
  if(o==null||!"file".equals(o.optString("type"))||!WORKFLOW.equals(o.optString("path"))||!"base64".equals(o.optString("encoding"))||!(o.opt("size") instanceof Number)||o.optLong("size")!=o.optDouble("size")||o.optLong("size")<1||o.optLong("size")>65536||!(o.opt("content") instanceof String)||o.optString("content").length()>131072)return false;
  byte[] raw=Base64.getDecoder().decode(o.getString("content").replaceAll("\\s+",""));
  return raw.length==o.getLong("size")&&WORKFLOW_SHA.equals(ArtifactPhoto.sha(raw));
 }
 static String readiness(String key,boolean privateRepo,String base,ReadOnly reader){
  if(!REPO.equals(key)||privateRepo||reader==null)return NO_REPO;
  try{
   JSONObject meta=reader.get("");
   if(meta==null||!REPO.equalsIgnoreCase(meta.optString("full_name"))||!Boolean.FALSE.equals(meta.opt("private"))||!"public".equals(meta.optString("visibility"))||!Boolean.FALSE.equals(meta.opt("archived"))||!Boolean.FALSE.equals(meta.opt("disabled")))return NO_REPO;
   String target=meta.optString("default_branch");if(target.isEmpty()||!target.equals(base))return UNVERIFIED;
   JSONObject w;try{w=reader.get("/actions/workflows/bob-docx-workshop069.yml");}catch(Exception e){return NOT_REGISTERED;}
   if(w==null||!WORKFLOW.equals(w.optString("path"))||!WORKFLOW_NAME.equals(w.optString("name"))||!"active".equals(w.optString("state"))||!w.optString("id").matches("[1-9][0-9]{0,20}"))return NOT_REGISTERED;
   if(!workflowAt(reader,reader.head(target)))return NOT_REGISTERED;
   if(!workflowAt(reader,reader.head(REF)))return UNVERIFIED;
   return READY_HOLD;
  }catch(Exception e){return UNVERIFIED;}
 }
}
