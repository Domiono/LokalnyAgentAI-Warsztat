package pl.localagent.ai;
import java.util.*;
import org.json.*;
public final class TestNativeFormIntent069{
 static void check(String q,JSONObject p,String kind,String mode,String fields)throws Exception{
  NativeFormIntent069.Action a=NativeFormIntent069.request(q,p);
  if(kind==null){if(a!=null)throw new AssertionError(q+" -> "+a.kind);return;}
  if(a==null||!kind.equals(a.kind)||!mode.equals(a.mode))throw new AssertionError(q+" -> "+(a==null?"null":a.kind+"/"+a.mode));
  if(fields==null){if(a.fields!=null)throw new AssertionError(q+" unexpected fields");}
  else if(!NativeFormIntent069.sameFields(a.fields,new JSONArray(fields)))throw new AssertionError(q+" fields "+a.fields+" != "+fields);
 }
 public static void main(String[] args)throws Exception{
  JSONObject p=new JSONObject().put("kind","native_form069").put("source_sha","aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa").put("archive_sha","bbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbb").put("build_state","source_ready");
  JSONObject plan=NativeFormIntent069.plan("create",null),ready=NativeFormIntent069.plan("create",new JSONArray("[{\"label\":\"Nazwa\",\"type\":\"tekst\"},{\"label\":\"Kwota\",\"type\":\"liczba\"},{\"label\":\"Data zakupu\",\"type\":\"data\"}]"));
  int n=0;
  check("Zrób mi aplikację na Androida do zapisywania zamówień",null,"ask","create",null);n++;
  check("Nazwa, Kwota i Data zakupu",plan,"create","create","[{\"label\":\"Nazwa\",\"type\":\"tekst\"},{\"label\":\"Kwota\",\"type\":\"liczba\"},{\"label\":\"Data zakupu\",\"type\":\"data\"}]");n++;
  check("Stwórz formularz na Androida: Nazwa (tekst), Kwota (liczba), Data zakupu (data)",null,"create","create","[{\"label\":\"Nazwa\",\"type\":\"tekst\"},{\"label\":\"Kwota\",\"type\":\"liczba\"},{\"label\":\"Data zakupu\",\"type\":\"data\"}]");n++;
  check("a możesz mi zrobić aplikację na Androida do zapisywania wydatków z polami Nazwa, Kwota, Data zakupu?",null,"create","create","[{\"label\":\"Nazwa\",\"type\":\"tekst\"},{\"label\":\"Kwota\",\"type\":\"liczba\"},{\"label\":\"Data zakupu\",\"type\":\"data\"}]");n++;
  check("Zrób formularz wydatków na Androidzie z polami Nazwa, Kwota, Data zakupu i eksport CSV",null,"create","create","[{\"label\":\"Nazwa\",\"type\":\"tekst\"},{\"label\":\"Kwota\",\"type\":\"liczba\"},{\"label\":\"Data zakupu\",\"type\":\"data\"}]");n++;
  check("Zrób formularz z polami Imię i nazwisko, Liczba dni, Termin zwrotu, Uwagi na Androida",null,"create","create","[{\"label\":\"Imię i nazwisko\",\"type\":\"tekst\"},{\"label\":\"Liczba dni\",\"type\":\"liczba\"},{\"label\":\"Termin zwrotu\",\"type\":\"data\"},{\"label\":\"Uwagi\",\"type\":\"tekst\"}]");n++;
  check("Zbuduj APK formularza do wydatków: Kategoria (tekst), Koszt (liczba), Termin (data)",null,"create_build","create_build","[{\"label\":\"Kategoria\",\"type\":\"tekst\"},{\"label\":\"Koszt\",\"type\":\"liczba\"},{\"label\":\"Termin\",\"type\":\"data\"}]");n++;
  check("Czy możesz zrobić formularz wydatków na Androida: Nazwa, Kwota, Data zakupu?",null,"info","create","[{\"label\":\"Nazwa\",\"type\":\"tekst\"},{\"label\":\"Kwota\",\"type\":\"liczba\"},{\"label\":\"Data zakupu\",\"type\":\"data\"}]");n++;
  check("Przygotuj APK",ready,"create_build","create_build","[{\"label\":\"Nazwa\",\"type\":\"tekst\"},{\"label\":\"Kwota\",\"type\":\"liczba\"},{\"label\":\"Data zakupu\",\"type\":\"data\"}]");n++;
  check("Przygotuj źródła",ready,"create","create","[{\"label\":\"Nazwa\",\"type\":\"tekst\"},{\"label\":\"Kwota\",\"type\":\"liczba\"},{\"label\":\"Data zakupu\",\"type\":\"data\"}]");n++;
  check("ale możesz przygotować apk?",p,"build_info","create",null);n++;
  check("Przygotuj APK",p,"build","create",null);n++;
  check("Przetestuj ten program",p,"test","create",null);n++;
  check("zainstaluj tę aplikację",p,"install_info","create",null);n++;
  check("Przygotuj apk i wyślij",p,"hold","create",null);n++;
  check("Przygotuj APK",plan,"ask","create",null);n++;
  check("Pole tekstowe Nazwa, pole liczbowe Kwota, Data zakupu",plan,"create","create","[{\"label\":\"Nazwa\",\"type\":\"tekst\"},{\"label\":\"Kwota\",\"type\":\"liczba\"},{\"label\":\"Data zakupu\",\"type\":\"data\"}]");n++;
  check("Pola: Nazwa, Kwota, Data zakupu",plan,"create","create","[{\"label\":\"Nazwa\",\"type\":\"tekst\"},{\"label\":\"Kwota\",\"type\":\"liczba\"},{\"label\":\"Data zakupu\",\"type\":\"data\"}]");n++;
  check("Zrób formularz na Androida z polami Nazwa, Kwota i wyślij na GitHuba",null,"hold","create",null);n++;
  check("Zrób formularz na Androida z polami Nazwa, PESEL",null,"hold","create",null);n++;
  check("Zrób formularz na Androida: Nazwa, nazwa",null,"hold","create",null);n++;
  check("Zrób formularz na Androida: Nazwa (obraz)",null,"hold","create",null);n++;
  check("Zrób formularz na Androida do obliczania podatku: Kwota, Podatek",null,"hold","create",null);n++;
  check("Zrób formularz na Androida z bazą danych: Nazwa, Kwota",null,"hold","create",null);n++;
  check("Zrób formularz na Androida i wyślij na GitHuba",null,"hold","create",null);n++;
  check("Pola: Nazwa, Kwota i zapisz do pliku",plan,"hold","create",null);n++;
  check("Zrób formularz HTML: Nazwa tekst; zapisz jako test.html",null,null,null,null);n++;
  check("a możesz mi zrobić program do odczytu plików docx na Androidzie?",p,null,null,null);n++;
  check("Nie rób formularza na Androida: Nazwa, Kwota",null,null,null,null);n++;
  check("Napisz bajkę o formularzu na Androida",null,null,null,null);n++;
  check("Opowiedz mi bajkę, proszę",plan,null,null,null);n++;
  check("Zrób aplikację do pogody na Androida z polami temperatura, data",null,null,null,null);n++;
  check("Zrób formularz do zapisywania pogody na Androida: Temperatura (liczba), Data",null,"create","create","[{\"label\":\"Temperatura\",\"type\":\"liczba\"},{\"label\":\"Data\",\"type\":\"data\"}]");n++;
  System.out.println("PASS actual Android native form natural typed parity "+n+" cases; complete schema and safe holds.");
 }
}
