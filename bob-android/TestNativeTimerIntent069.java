package pl.localagent.ai;
import org.json.*;
public final class TestNativeTimerIntent069{
 static void check(String q,JSONObject p,String kind,String mode,String presets)throws Exception{
  NativeTimerIntent069.Action a=NativeTimerIntent069.request(q,p);
  if(kind==null){if(a!=null)throw new AssertionError(q+" -> "+a.kind);return;}
  if(a==null||!kind.equals(a.kind)||!mode.equals(a.mode))throw new AssertionError(q+" -> "+(a==null?"null":a.kind+"/"+a.mode));
  if(presets==null){if(a.presets!=null)throw new AssertionError(q+" unexpected presets");}
  else if(a.presets==null||!a.presets.toString().equals(new JSONArray(presets).toString()))throw new AssertionError(q+" presets "+a.presets+" != "+presets);
 }
 public static void main(String[] args)throws Exception{
  check("Zrób mi minutnik na Androida",null,"ask","create",null);
  check("Praca: 25 minut, Przerwa: 5 minut",new JSONObject("{\"kind\":\"native_timer_plan069\",\"mode\":\"create\",\"presets\":null}"),"create","create","[{\"label\":\"Praca\",\"seconds\":1500},{\"label\":\"Przerwa\",\"seconds\":300}]");
  check("Zrób stoper na Androida",null,"create","create","[]");
  check("sam stoper",new JSONObject("{\"kind\":\"native_timer_plan069\",\"mode\":\"create\",\"presets\":null}"),"create","create","[]");
  check("Czy możesz zrobić stoper na Androida?",null,"info","create","[]");
  check("Stwórz minutnik na telefon z czasami Praca 25 min i Przerwa 5 min",null,"create","create","[{\"label\":\"Praca\",\"seconds\":1500},{\"label\":\"Przerwa\",\"seconds\":300}]");
  check("Zrób minutnik i stoper na Androida: Praca 25min, Przerwa 5min",null,"create","create","[{\"label\":\"Praca\",\"seconds\":1500},{\"label\":\"Przerwa\",\"seconds\":300}]");
  check("Zrób minutnik na Androida bez alarmu w tle: Praca 25 min, Przerwa 5 min",null,"create","create","[{\"label\":\"Praca\",\"seconds\":1500},{\"label\":\"Przerwa\",\"seconds\":300}]");
  check("A możesz mi zrobić minutnik na Androidzie: Praca 25 min, Przerwa 5 min?",null,"create","create","[{\"label\":\"Praca\",\"seconds\":1500},{\"label\":\"Przerwa\",\"seconds\":300}]");
  check("Czy możesz zrobić minutnik na Androida: Praca: 25 minut, Przerwa: 5 minut?",null,"info","create","[{\"label\":\"Praca\",\"seconds\":1500},{\"label\":\"Przerwa\",\"seconds\":300}]");
  check("Zrób mi minutnik na telefon na 5 minut",null,"create","create","[{\"label\":\"5 minut\",\"seconds\":300}]");
  check("Zrób aplikację na Androida do odmierzania czasu",null,"ask","create",null);
  check("Zrób program do odliczania czasu na Androida: Seria 1: 30s",null,"create","create","[{\"label\":\"Seria 1\",\"seconds\":30}]");
  check("czasy: Trening 1h30min, Przerwa 45s",new JSONObject("{\"kind\":\"native_timer_plan069\",\"mode\":\"create\",\"presets\":null}"),"create","create","[{\"label\":\"Trening\",\"seconds\":5400},{\"label\":\"Przerwa\",\"seconds\":45}]");
  check("Przygotuj źródła",new JSONObject("{\"kind\":\"native_timer_plan069\",\"mode\":\"create\",\"presets\":[{\"label\":\"Praca\",\"seconds\":1500},{\"label\":\"Przerwa\",\"seconds\":300}]}"),"create","create","[{\"label\":\"Praca\",\"seconds\":1500},{\"label\":\"Przerwa\",\"seconds\":300}]");
  check("Przygotuj APK",new JSONObject("{\"kind\":\"native_timer_plan069\",\"mode\":\"create\",\"presets\":[{\"label\":\"Praca\",\"seconds\":1500},{\"label\":\"Przerwa\",\"seconds\":300}]}"),"create_build","create_build","[{\"label\":\"Praca\",\"seconds\":1500},{\"label\":\"Przerwa\",\"seconds\":300}]");
  check("Zbuduj APK minutnika: Trening 1 godzina 30 minut, Przerwa 45 sekund",null,"create_build","create_build","[{\"label\":\"Trening\",\"seconds\":5400},{\"label\":\"Przerwa\",\"seconds\":45}]");
  check("Przygotuj APK",new JSONObject("{\"kind\":\"native_timer_plan069\",\"mode\":\"create\",\"presets\":null}"),"ask","create",null);
  check("Zbuduj APK minutnika",null,"ask","create_build",null);
  check("ale możesz przygotować apk?",new JSONObject("{\"kind\":\"native_timer069\",\"source_sha\":\"aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa\",\"archive_sha\":\"bbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbb\",\"build_state\":\"source_ready\"}"),"build_info","create",null);
  check("Przygotuj APK",new JSONObject("{\"kind\":\"native_timer069\",\"source_sha\":\"aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa\",\"archive_sha\":\"bbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbb\",\"build_state\":\"source_ready\"}"),"build","create",null);
  check("Przetestuj ten program",new JSONObject("{\"kind\":\"native_timer069\",\"source_sha\":\"aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa\",\"archive_sha\":\"bbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbb\",\"build_state\":\"source_ready\"}"),"test","create",null);
  check("zainstaluj tę aplikację",new JSONObject("{\"kind\":\"native_timer069\",\"source_sha\":\"aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa\",\"archive_sha\":\"bbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbb\",\"build_state\":\"source_ready\"}"),"install_info","create",null);
  check("Przygotuj apk i wyślij",new JSONObject("{\"kind\":\"native_timer069\",\"source_sha\":\"aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa\",\"archive_sha\":\"bbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbb\",\"build_state\":\"source_ready\"}"),"hold","create",null);
  check("Zrób minutnik na Androida: Praca 10 min i wyślij",new JSONObject("{\"kind\":\"native_timer069\",\"source_sha\":\"aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa\",\"archive_sha\":\"bbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbb\",\"build_state\":\"source_ready\"}"),"hold","create",null);
  check("Zrób minutnik na Androida: PESEL 3 min",new JSONObject("{\"kind\":\"native_timer069\",\"source_sha\":\"aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa\",\"archive_sha\":\"bbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbb\",\"build_state\":\"source_ready\"}"),"hold","create",null);
  check("Zrób minutnik na Androida: Praca 24h 1s",null,"hold","create",null);
  check("Zrób minutnik na Androida: Praca 1h 90min",null,"hold","create",null);
  check("Zrób minutnik na Androida: Praca 25 min, praca 5 min",null,"hold","create",null);
  check("Zrób minutnik na Androida: Stoper 5 min",null,"hold","create",null);
  check("Zrób minutnik na Androida: Praca 0s",null,"hold","create",null);
  check("Zrób stoper na Androida z alarmem w tle",null,"hold","create",null);
  check("Zrób minutnik na Androida: Praca 1,5 godziny",null,"hold","create",null);
  check("ustaw minutnik na 5 minut",null,null,null,null);
  check("Ile sekund ma 5 minut?",null,null,null,null);
  check("Opowiedz bajkę o stoperze na Androida",null,null,null,null);
  check("Zrób formularz na Androida: Nazwa, Kwota",new JSONObject("{\"kind\":\"native_timer069\",\"source_sha\":\"aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa\",\"archive_sha\":\"bbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbb\",\"build_state\":\"source_ready\"}"),null,null,null);
  check("Zrób kalkulator na Androida: cena razy dni",new JSONObject("{\"kind\":\"native_timer069\",\"source_sha\":\"aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa\",\"archive_sha\":\"bbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbb\",\"build_state\":\"source_ready\"}"),null,null,null);
  check("a możesz mi zrobić program do odczytu plików docx na Androidzie?",new JSONObject("{\"kind\":\"native_timer069\",\"source_sha\":\"aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa\",\"archive_sha\":\"bbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbb\",\"build_state\":\"source_ready\"}"),null,null,null);
  check("Zrób minutnik na Androida: Trening 1 godzina i 30 minut, Przerwa 45 sekund",null,"create","create","[{\"label\":\"Trening\",\"seconds\":5400},{\"label\":\"Przerwa\",\"seconds\":45}]");
  check("Zbuduj APK minutnika i stopera: Praca 25 minut, Przerwa 5 minut",null,"create_build","create_build","[{\"label\":\"Praca\",\"seconds\":1500},{\"label\":\"Przerwa\",\"seconds\":300}]");
  check("Zrób minutnik na Androida: Praca 5 minut i 10 minut",null,"hold","create",null);
  System.out.println("PASS actual Android native timer intent 42 cases.");
 }
}
