package pl.localagent.ai;
import java.io.*;
import java.net.*;
import java.math.*;
import java.time.LocalDate;
import java.text.Normalizer;
import java.util.*;
import java.util.regex.*;
import javax.net.ssl.HttpsURLConnection;
import org.json.*;
final class ImgwWeather057{
 static final String HOST="danepubliczne.imgw.pl",URL="https://"+HOST+"/api/data/synop";static final int CAP=128*1024;
 static long cachedAt;static List<Row> cached;
 static String request(String text){Matcher m=Pattern.compile("(?iu)(?:pogoda(?:\\s+w)?|jaka jest pogoda w|sprawdź pogodę w|sprawdz pogode w|jaka temperatura w)\\s+([A-Za-ząćęłńóśźż .-]{2,50})[?!]?").matcher(text.trim());return m.matches()?m.group(1).trim():null;}
 static String norm(String s){return Normalizer.normalize(s.toLowerCase(Locale.ROOT).replace('ł','l'),Normalizer.Form.NFKD).replaceAll("[^a-z0-9]","");}
 static String alias(String key){switch(key){case "krakowie":return "krakow";case "warszawie":return "warszawa";case "poznaniu":return "poznan";case "wroclawiu":return "wroclaw";case "gdansku":return "gdansk";case "lodzi":return "lodz";case "katowicach":return "katowice";case "szczecinie":return "szczecin";case "lublinie":return "lublin";default:return key;}}
 static final class Row{final String name,day,temp,humidity;final int hour;Row(String n,String d,int h,String t,String u){name=n;day=d;hour=h;temp=t;humidity=u;}}
 static String number(JSONObject r,String field,String lo,String hi){Object x=r.opt(field);if(!(x instanceof String)||!((String)x).matches("-?\\d{1,4}(?:\\.\\d{1,3})?"))return null;BigDecimal n=new BigDecimal((String)x);return n.compareTo(new BigDecimal(lo))>=0&&n.compareTo(new BigDecimal(hi))<=0?(String)x:null;}
 static List<Row> parse(byte[] raw)throws Exception{
  if(raw.length>CAP)throw new IOException("limit");JSONArray data=new JSONArray(new String(raw,java.nio.charset.StandardCharsets.UTF_8));if(data.length()<1||data.length()>150)throw new IOException("format");
  List<Row> rows=new ArrayList<>();for(int i=0;i<data.length();i++){JSONObject r=data.optJSONObject(i);if(r==null)continue;Object name=r.opt("stacja"),day=r.opt("data_pomiaru"),hour=r.opt("godzina_pomiaru");
   if(!(name instanceof String)||!((String)name).matches("[A-Za-zĄĆĘŁŃÓŚŹŻąćęłńóśźż .-]{2,60}")||!(day instanceof String)||!((String)day).matches("\\d{4}-\\d{2}-\\d{2}")||!(hour instanceof String)||!((String)hour).matches("\\d{1,2}"))continue;
   try{LocalDate.parse((String)day);int h=Integer.parseInt((String)hour);if(h>23)continue;String t=number(r,"temperatura","-90","60");if(t!=null)rows.add(new Row((String)name,(String)day,h,t,number(r,"wilgotnosc_wzgledna","0","100")));}catch(Exception ignored){}
  }if(rows.isEmpty())throw new IOException("no measured stations");return rows;
 }
 static String answer(List<Row> rows,String place,boolean fromCache){
  String key=alias(norm(place));Row found=null;int count=0;for(Row r:rows)if(norm(r.name).equals(key)){found=r;count++;}
  if(count!=1)return "Nie potwierdziłem jednej stacji IMGW dla tej nazwy. Podaj dokładną nazwę stacji synoptycznej. Nie zgaduję pogody. Źródło: "+URL;
  String out="IMGW-PIB — stacja "+found.name+": temperatura "+found.temp+" °C, pomiar "+found.day+", godzina raportowana "+String.format(Locale.ROOT,"%02d",found.hour)+":00.";
  if(found.humidity!=null)out+=" Wilgotność względna "+found.humidity+"%.";if(fromCache)out+="\nZapisany odczyt, bez ponownego łączenia.";
  return out+"\nTo ostatni dostępny pomiar stacji, nie prognoza ani pomiar pod Twoim adresem. Źródło: "+URL;
 }
 static synchronized String run(String place)throws Exception{
  if(!place.matches("(?iu)[A-Za-ząćęłńóśźż .-]{2,50}")||norm(place).isEmpty())throw new IOException("place");long now=android.os.SystemClock.elapsedRealtime();if(cached!=null&&now-cachedAt<120000)return answer(cached,place,true);
  PublicWeb.checkCooldown(HOST);HttpsURLConnection c=(HttpsURLConnection)new URL(URL).openConnection(Proxy.NO_PROXY);c.setInstanceFollowRedirects(false);c.setUseCaches(false);c.setConnectTimeout(18000);c.setReadTimeout(18000);c.setRequestMethod("GET");c.setRequestProperty("Accept","application/json");c.setRequestProperty("Accept-Encoding","identity");c.setRequestProperty("User-Agent","BobAI/0.57 public IMGW observations");
  try{int status=c.getResponseCode();if(status==429)PublicWeb.rateLimit(HOST,c.getHeaderField("Retry-After"));String type=c.getContentType(),enc=c.getHeaderField("Content-Encoding");
   if(status!=200||type==null||!type.toLowerCase(Locale.ROOT).startsWith("application/json")||enc!=null&&!enc.equalsIgnoreCase("identity"))throw new IOException("response");
   List<Row> result;try(InputStream in=c.getInputStream()){result=parse(ArtifactPhoto.readBounded(in,CAP));}cached=result;cachedAt=android.os.SystemClock.elapsedRealtime();return answer(result,place,false);
  }finally{c.disconnect();}
 }
}
