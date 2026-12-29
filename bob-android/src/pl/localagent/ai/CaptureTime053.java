package pl.localagent.ai;
import java.time.*;
import java.time.format.DateTimeFormatter;
import java.util.Locale;
import org.json.*;
/** Successful capture time is the device clock, not a freshness promise. */
final class CaptureTime053{
 static long now(){return System.currentTimeMillis();}
 static String label(JSONObject source){
  Object raw=source==null?null:source.opt("read_at_epoch_ms");if(!(raw instanceof Integer||raw instanceof Long))return "Czas odczytu nie został zapisany.";
  long n=((Number)raw).longValue();if(n<=0||n>=4102444800000L)return "Czas odczytu nie został zapisany.";
  try{return "Odczyt zapisany: "+DateTimeFormatter.ofPattern("yyyy-MM-dd HH:mm:ss 'UTC'",Locale.ROOT).withZone(ZoneOffset.UTC).format(Instant.ofEpochMilli(n))+" (zegar urządzenia).";}catch(Exception e){return "Czas odczytu nie został zapisany.";}
 }
}
