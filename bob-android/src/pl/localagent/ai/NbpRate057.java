package pl.localagent.ai;
import java.io.*;
import java.net.*;
import java.math.*;
import java.time.LocalDate;
import java.util.*;
import java.util.regex.*;
import javax.net.ssl.HttpsURLConnection;
import org.json.*;
final class NbpRate057{
 static final String HOST="api.nbp.pl";static final int CAP=16384;
 static final LinkedHashMap<String,Entry> cache=new LinkedHashMap<>();
 static String code(String v){switch(v.toLowerCase(Locale.ROOT)){case "euro":return "EUR";case "dolara":case "dolar":return "USD";case "funta":case "funt":return "GBP";default:return v.toUpperCase(Locale.ROOT);}}
 static String[] request(String text){
  Matcher m=Pattern.compile("(?iu)(?:sprawdź|sprawdz|pokaż|pokaz|jaki jest|ile wynosi)\\s+kurs\\s+(?:nbp\\s+)?([A-Za-z]{3}|euro|dolara|dolar|funta|funt)(?:\\s+nbp)?[?!]?").matcher(text.trim());if(m.matches())return new String[]{code(m.group(1)),null};
  m=Pattern.compile("(?iu)przelicz\\s+(\\d{1,8}(?:[.,]\\d{1,2})?)\\s+([A-Za-z]{3}|euro)\\s+na\\s+pln\\s+(?:według|wedlug)\\s+nbp[?!]?").matcher(text.trim());return m.matches()?new String[]{code(m.group(2)),m.group(1).replace(',','.')}:null;
 }
 static String url(String code){return "https://"+HOST+"/api/exchangerates/rates/a/"+code.toLowerCase(Locale.ROOT)+"/?format=json";}
 static final class Entry{final long at;final BigDecimal mid;final String day,no;Entry(long at,BigDecimal mid,String day,String no){this.at=at;this.mid=mid;this.day=day;this.no=no;}}
 static Entry parse(byte[] raw,String code)throws Exception{
  if(raw.length>CAP)throw new IOException("limit");String text=new String(raw,java.nio.charset.StandardCharsets.UTF_8);JsonFormat052.validate(text);JSONObject obj=new JSONObject(text);JSONArray rates=obj.optJSONArray("rates");
  if(!"A".equals(obj.opt("table"))||!code.equals(obj.opt("code"))||rates==null||rates.length()!=1)throw new IOException("response");
  JSONObject r=rates.getJSONObject(0);Object mid=r.opt("mid"),day=r.opt("effectiveDate"),no=r.opt("no");if(!(mid instanceof Number)||!(day instanceof String)||!(no instanceof String))throw new IOException("rate");
  JsonValues057.Rec exact=JsonValues057.records(text).get("/rates/0/mid");if(exact==null||!"number".equals(exact.type))throw new IOException("rate");BigDecimal n=(BigDecimal)exact.value;if(n.signum()<=0||n.compareTo(new BigDecimal("1000000"))>0||n.scale()>8||!((String)day).matches("\\d{4}-\\d{2}-\\d{2}")||!LocalDate.parse((String)day).toString().equals(day)||!((String)no).matches("\\d{1,4}/A/NBP/\\d{4}"))throw new IOException("rate");
  return new Entry(android.os.SystemClock.elapsedRealtime(),n,(String)day,(String)no);
 }
 static String answer(String code,String amount,Entry e,boolean cached){
  String out="NBP, tabela A: 1 "+code+" = "+e.mid.toPlainString()+" PLN (kurs średni, data publikacji "+e.day+", tabela "+e.no+").";
  if(amount!=null){BigDecimal n=new BigDecimal(amount);out+="\n"+n.toPlainString()+" "+code+" ≈ "+n.multiply(e.mid).setScale(2,RoundingMode.HALF_UP).toPlainString()+" PLN (przeliczenie lokalne).";}
  if(cached)out+="\nZapisany odczyt, bez ponownego łączenia.";
  return out+"\nTo nie kurs transakcyjny kantoru ani banku. Źródło: "+url(code);
 }
 static synchronized String run(String code,String amount)throws Exception{
  if(!code.matches("[A-Z]{3}")||amount!=null&&!amount.matches("\\d{1,8}(?:\\.\\d{1,2})?"))throw new IOException("request");
  Entry old=cache.get(code);long now=android.os.SystemClock.elapsedRealtime();if(old!=null&&now-old.at<60000)return answer(code,amount,old,true);
  PublicWeb.checkCooldown(HOST);HttpsURLConnection c=(HttpsURLConnection)new URL(url(code)).openConnection(Proxy.NO_PROXY);c.setInstanceFollowRedirects(false);c.setUseCaches(false);c.setConnectTimeout(18000);c.setReadTimeout(18000);c.setRequestMethod("GET");c.setRequestProperty("Accept","application/json");c.setRequestProperty("Accept-Encoding","identity");c.setRequestProperty("User-Agent","BobAI/0.57 public NBP rate");
  try{int status=c.getResponseCode();if(status==429)PublicWeb.rateLimit(HOST,c.getHeaderField("Retry-After"));String type=c.getContentType(),enc=c.getHeaderField("Content-Encoding");
   if(status!=200||type==null||!type.toLowerCase(Locale.ROOT).startsWith("application/json")||enc!=null&&!enc.equalsIgnoreCase("identity"))throw new IOException("response");
   Entry e;try(InputStream in=c.getInputStream()){e=parse(ArtifactPhoto.readBounded(in,CAP),code);}if(cache.size()>=8)cache.remove(cache.keySet().iterator().next());cache.put(code,e);return answer(code,amount,e,false);
  }finally{c.disconnect();}
 }
}
