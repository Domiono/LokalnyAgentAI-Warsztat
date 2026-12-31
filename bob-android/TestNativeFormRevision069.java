package pl.localagent.ai;
import java.util.*;
import org.json.*;
public final class TestNativeFormRevision069{
 static void check(String q,JSONObject p,String kind,String left,String right){
  NativeFormRevision069.Command c=NativeFormRevision069.request(q,p);
  if(kind==null){if(c!=null)throw new AssertionError(q+" -> "+c.kind);return;}
  if(c==null||!kind.equals(c.kind)||!Objects.equals(left,c.left)||!Objects.equals(right,c.right))throw new AssertionError(q+" unexpected command");
 }
 static JSONArray changed(JSONArray old,String q,JSONObject p,JSONArray want)throws Exception{
  NativeFormRevision069.Result r=NativeFormRevision069.apply(old,NativeFormRevision069.request(q,p));
  if(!r.changed||!NativeFormIntent069.sameFields(r.fields,want)||NativeForm069.packageName(old).equals(NativeForm069.packageName(r.fields)))throw new AssertionError(q+" unexpected schema");
  return r.fields;
 }
 static void held(JSONArray fields,String q,JSONObject p)throws Exception{
  try{NativeFormRevision069.apply(fields,NativeFormRevision069.request(q,p));}catch(IllegalArgumentException|java.io.IOException expected){return;}throw new AssertionError("Not held: "+q);
 }
 public static void main(String[] args)throws Exception{
  JSONObject p=new JSONObject().put("kind","native_form069").put("source_sha","aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa").put("archive_sha","bbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbb").put("build_state","source_ready");
  int cases=0;
  check("Dodaj pole Telefon",p,"add","Telefon",null);cases++;
  check("a możesz dodać do formularza pola Uwagi, Termin zwrotu?",p,"add","Uwagi, Termin zwrotu",null);cases++;
  check("Zmień nazwę pola Kwota na Koszt",p,"rename","Kwota","Koszt");cases++;
  check("Usuń pole Data zakupu",p,"remove","Data zakupu",null);cases++;
  check("Zmień typ pola Koszt na tekst",p,"type","Koszt","tekst");cases++;
  check("Ustaw pole Kwota na liczbowe",p,"type","Kwota","liczbowe");cases++;
  check("zmień typ pola Data zakupu na tekst",p,"type","Data zakupu","tekst");cases++;
  check("Przemianuj pole „Nazwa” na Przedmiot",p,"rename","„Nazwa”","Przedmiot");cases++;
  check("Usuń z formularza pole Uwagi",p,"remove","Uwagi",null);cases++;
  check("Zmień pole Kwota na Koszt",p,"hold",null,null);cases++;
  check("Dodaj pole Uwagi i zbuduj APK",p,"hold",null,null);cases++;
  check("Usuń pole Kwota i wyślij",p,"hold",null,null);cases++;
  check("Dodaj do formularza przycisk oblicz",p,"hold",null,null);cases++;
  check("Zmień nazwę formularza na Moje wydatki",p,"hold",null,null);cases++;
  check("Dodaj pole Telefon",null,null,null,null);cases++;
  check("Dodaj pole Telefon",new JSONObject().put("kind","local_app064"),null,null,null);cases++;
  check("Przygotuj APK",p,null,null,null);cases++;
  check("Zrób mi program do odczytu plików docx na Androidzie",p,null,null,null);cases++;
  check("Nie usuwaj pola Kwota",p,null,null,null);cases++;
  JSONArray old=new JSONArray("[{\"label\":\"Nazwa\",\"type\":\"tekst\"},{\"label\":\"Kwota\",\"type\":\"liczba\"},{\"label\":\"Data zakupu\",\"type\":\"data\"}]");
  JSONArray added=changed(old,"Dodaj pole Telefon",p,new JSONArray("[{\"label\":\"Nazwa\",\"type\":\"tekst\"},{\"label\":\"Kwota\",\"type\":\"liczba\"},{\"label\":\"Data zakupu\",\"type\":\"data\"},{\"label\":\"Telefon\",\"type\":\"tekst\"}]"));
  JSONArray renamed=changed(added,"Zmień nazwę pola Kwota na Koszt",p,new JSONArray("[{\"label\":\"Nazwa\",\"type\":\"tekst\"},{\"label\":\"Koszt\",\"type\":\"liczba\"},{\"label\":\"Data zakupu\",\"type\":\"data\"},{\"label\":\"Telefon\",\"type\":\"tekst\"}]"));
  JSONArray removed=changed(renamed,"Usuń pole Data zakupu",p,new JSONArray("[{\"label\":\"Nazwa\",\"type\":\"tekst\"},{\"label\":\"Koszt\",\"type\":\"liczba\"},{\"label\":\"Telefon\",\"type\":\"tekst\"}]"));
  JSONArray typed=changed(removed,"Zmień typ pola Koszt na tekst",p,new JSONArray("[{\"label\":\"Nazwa\",\"type\":\"tekst\"},{\"label\":\"Koszt\",\"type\":\"tekst\"},{\"label\":\"Telefon\",\"type\":\"tekst\"}]"));

  NativeFormRevision069.Result noop=NativeFormRevision069.apply(old,NativeFormRevision069.request("Ustaw pole Kwota na liczbowe",p));
  if(noop.changed||!NativeFormIntent069.sameFields(noop.fields,old))throw new AssertionError("no-op");
  held(old,"Dodaj pole Kwota",p);held(old,"Usuń pole Data",p);held(old,"Dodaj pole Uwagi i zbuduj APK",p);
  JSONArray ambiguous=new JSONArray("[{\"label\":\"Cena\",\"type\":\"liczba\"},{\"label\":\"Cena na dobę\",\"type\":\"liczba\"}]");
  held(ambiguous,"Zmień nazwę pola Cena na dobę na Stawka",p);
  changed(ambiguous,"Zmień nazwę pola „Cena na dobę” na Stawka",p,new JSONArray("[{\"label\":\"Cena\",\"type\":\"liczba\"},{\"label\":\"Stawka\",\"type\":\"liczba\"}]"));
  System.out.println("PASS actual Android native form revision "+cases+" natural routes and exact add/rename/remove/type/no-op/ambiguous schema checks");
 }
}
