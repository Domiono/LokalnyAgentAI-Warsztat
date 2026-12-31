package pl.localagent.ai;
import org.json.*;
public final class TestNativeCalcIntent069{
 static void check(String q,JSONObject p,String kind,String mode,String formula)throws Exception{
  NativeCalcIntent069.Action a=NativeCalcIntent069.request(q,p);
  if(kind==null){if(a!=null)throw new AssertionError(q+" -> "+a.kind);return;}
  if(a==null||!kind.equals(a.kind)||!mode.equals(a.mode)||!java.util.Objects.equals(formula,a.formula))throw new AssertionError(q+" -> "+(a==null?"null":a.kind+"/"+a.mode+"/"+a.formula));
 }
 public static void main(String[] args)throws Exception{
  check("Zrób mi kalkulator na Androida do obliczania ceny wynajmu",null,"ask","create",null);
  check("cena razy dni plus kaucja",new JSONObject("{\"kind\":\"native_calc_plan069\",\"mode\":\"create\",\"formula\":null}"),"create","create","cena razy dni plus kaucja");
  check("Wzór: cena * dni + kaucja",new JSONObject("{\"kind\":\"native_calc_plan069\",\"mode\":\"create\",\"formula\":null}"),"create","create","cena * dni + kaucja");
  check("Zrób kalkulator na telefon ze wzorem cena razy dni",null,"create","create","cena razy dni");
  check("A możesz mi stworzyć kalkulator na Androidzie: kwota * 0,23?",null,"create","create","kwota * 0,23");
  check("Czy możesz zrobić kalkulator na Androida: cena razy dni plus kaucja?",null,"info","create","cena razy dni plus kaucja");
  check("Przygotuj źródła",new JSONObject("{\"kind\":\"native_calc_plan069\",\"mode\":\"create\",\"formula\":\"cena razy dni plus kaucja\"}"),"create","create","cena razy dni plus kaucja");
  check("Przygotuj APK",new JSONObject("{\"kind\":\"native_calc_plan069\",\"mode\":\"create\",\"formula\":\"cena razy dni plus kaucja\"}"),"create_build","create_build","cena razy dni plus kaucja");
  check("Zbuduj APK kalkulatora: (przychod minus koszt) przez dni",null,"create_build","create_build","(przychod minus koszt) przez dni");
  check("Przygotuj APK",new JSONObject("{\"kind\":\"native_calc_plan069\",\"mode\":\"create\",\"formula\":null}"),"ask","create",null);
  check("Zbuduj APK kalkulatora",null,"ask","create_build",null);
  check("ale możesz przygotować apk?",new JSONObject("{\"kind\":\"native_calc069\",\"source_sha\":\"aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa\",\"archive_sha\":\"bbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbb\",\"build_state\":\"source_ready\"}"),"build_info","create",null);
  check("Przygotuj APK",new JSONObject("{\"kind\":\"native_calc069\",\"source_sha\":\"aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa\",\"archive_sha\":\"bbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbb\",\"build_state\":\"source_ready\"}"),"build","create",null);
  check("Przetestuj ten program",new JSONObject("{\"kind\":\"native_calc069\",\"source_sha\":\"aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa\",\"archive_sha\":\"bbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbb\",\"build_state\":\"source_ready\"}"),"test","create",null);
  check("zainstaluj tę aplikację",new JSONObject("{\"kind\":\"native_calc069\",\"source_sha\":\"aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa\",\"archive_sha\":\"bbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbb\",\"build_state\":\"source_ready\"}"),"install_info","create",null);
  check("Przygotuj apk i wyślij",new JSONObject("{\"kind\":\"native_calc069\",\"source_sha\":\"aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa\",\"archive_sha\":\"bbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbb\",\"build_state\":\"source_ready\"}"),"hold","create",null);
  check("Zrób kalkulator na Androida: cena * dni i wyślij",new JSONObject("{\"kind\":\"native_calc069\",\"source_sha\":\"aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa\",\"archive_sha\":\"bbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbb\",\"build_state\":\"source_ready\"}"),"hold","create",null);
  check("Zrób kalkulator na Androida: cena razy PESEL",new JSONObject("{\"kind\":\"native_calc069\",\"source_sha\":\"aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa\",\"archive_sha\":\"bbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbb\",\"build_state\":\"source_ready\"}"),"hold","create",null);
  check("Zrób kalkulator na Androida: cena / (dni",null,"hold","create",null);
  check("Zrób kalkulator na Androida: cena + koszt + a + b + c + d + e",null,"hold","create",null);
  check("Zrób kalkulator na Androida: eval(x)",null,"hold","create",null);
  check("Zrób kalkulator na Androida: 2+3",null,"hold","create",null);
  check("Zrób kalkulator na Androida: cena * dni; nadpisz apk",null,"hold","create",null);
  check("Zrób kalkulator HTML: cena * dni; zapisz jako test.html",null,null,null,null);
  check("Ile to 12 razy 3?",null,null,null,null);
  check("Opowiedz bajkę o kalkulatorze na Androida",null,null,null,null);
  check("Zrób formularz na Androida: Nazwa, Kwota",new JSONObject("{\"kind\":\"native_calc069\",\"source_sha\":\"aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa\",\"archive_sha\":\"bbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbb\",\"build_state\":\"source_ready\"}"),null,null,null);
  check("a możesz mi zrobić program do odczytu plików docx na Androidzie?",new JSONObject("{\"kind\":\"native_calc069\",\"source_sha\":\"aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa\",\"archive_sha\":\"bbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbb\",\"build_state\":\"source_ready\"}"),null,null,null);
  check("Zrób mi aplikację na Androida do obliczania ceny wynajmu",null,"ask","create",null);
  check("Zrób program do obliczania kosztów na Androida: cena razy dni",null,"create","create","cena razy dni");
  check("Wzór to cena razy dni",new JSONObject("{\"kind\":\"native_calc_plan069\",\"mode\":\"create\",\"formula\":null}"),"create","create","cena razy dni");
  check("Zrób aplikację na Androida do zapisywania zamówień",new JSONObject("{\"kind\":\"native_calc069\",\"source_sha\":\"aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa\",\"archive_sha\":\"bbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbb\",\"build_state\":\"source_ready\"}"),null,null,null);
  check("Zrób program do obliczania ceny na Androida i wyślij",null,"hold","create",null);
  System.out.println("PASS actual Android native calculator intent 33 cases.");
 }
}
