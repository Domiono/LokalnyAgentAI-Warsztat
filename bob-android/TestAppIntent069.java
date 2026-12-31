package pl.localagent.ai;
import org.json.*;
public final class TestAppIntent069{
 public static void main(String[] args)throws Exception{
  JSONObject p=new JSONObject().put("kind","docx_program069").put("source_sha","aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa").put("archive_sha","bbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbb").put("build_state","source_ready");
  int n=0;
  same("a możesz mi zrobić program do odczytu plików docx na Androidzie?",null,"create");n++;
  same("Stwórz czytnik dokumentów DOCX dla Androida",null,"create");n++;
  same("Bob, przygotuj mi aplikację na Androida do otwierania plików .docx offline",null,"create");n++;
  same("Utwórz program który wyświetla tekst z dokumentów DOCX pod Androida",null,"create");n++;
  same("Czy mógłbyś dla mnie napisać aplikację do przeglądania dokumentów Word DOCX na telefon z Androidem?",null,"create");n++;
  same("Zbuduj APK dla czytnika dokumentów DOCX",null,"create_build");n++;
  same("Czy możesz zrobić program do czytania plików DOCX na Androida?",null,"docx_info");n++;
  same("ale możesz przygotować apk?",p,"build_info");n++;
  same("Przygotuj APK",p,"build");n++;
  same("możesz mi skompilować apk z tych źródeł",p,"build");n++;
  same("czy mogę zainstalować tę aplikację?",p,"install_info");n++;
  same("zainstaluj tę aplikację",p,"install_info");n++;
  same("Przetestuj ten program",p,"test");n++;
  same("czy ta aplikacja jest przetestowana na androidzie?",p,"test");n++;
  same("Czy potrafisz tworzyć aplikacje na Androida?",null,"generic_info");n++;
  same("Czy możesz przygotować apk?",null,"generic_info");n++;
  same("Przygotuj apk",null,"missing");n++;
  same("Przygotuj apk",AppIntent069.plan(true),"create_build");n++;
  same("przygotuj źródła",AppIntent069.plan(true),"create");n++;
  same("Przygotuj źródła",p,"status");n++;
  same("Przygotuj APK",AppIntent069.plan(false),"other");n++;
  same("Zrób mi aplikację na Androida do prognozy pogody",null,"other");n++;
  same("Zrób program do odczytu docx na Androidzie i wyślij",null,"hold");n++;
  same("Przygotuj apk, a potem zainstaluj",p,"hold");n++;
  same("Przygotuj apk i opublikuj na GitHubie",null,"hold");n++;
  same("Przetestuj ten program i wyślij",p,"hold");n++;
  same("Zrób program do czytania plików DOCX i PDF na Androida",null,"hold");n++;
  same("Napisz mi bajkę o programie na Androida",null,null);n++;
  same("Nie rób aplikacji do docx na Androidzie",null,null);n++;
  same("Jak wygląda kod do odczytu docx na Androidzie?",null,null);n++;
  same("Porównaj archiwa stary.apk i nowy.apk",null,null);n++;
  same("Zbuduj APK z projektu Godot",p,null);n++;
  same("Sprawdź eksport Android w Godot",null,null);n++;
  same("Czy ten plik docx zawiera tekst?",null,null);n++;
  same("Zrób mi formularz HTML: Towar tekst; zapisz jako test.html",null,null);n++;
  same("Przygotuj apk z /tmp/obcy",null,null);n++;
  System.out.println("PASS Android typed application intent: "+n+" real Polish/held cases");
 }
 static void same(String q,JSONObject p,String r){String got=AppIntent069.classify(q,p);if(!java.util.Objects.equals(got,r))throw new AssertionError(q+" -> "+got+" != "+r);}
}
