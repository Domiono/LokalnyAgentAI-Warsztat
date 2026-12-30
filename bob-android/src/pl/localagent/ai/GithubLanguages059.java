package pl.localagent.ai;
import java.io.*;
import java.net.*;
import java.nio.charset.StandardCharsets;
import java.util.*;
import java.util.regex.*;
import javax.net.ssl.HttpsURLConnection;
import org.json.*;
final class GithubLanguages059{
 static final String HOST=GithubIssues056.HOST,REPO=GithubIssues056.REPO;static final int CAP=GithubIssues056.CAP;
 static final LinkedHashMap<String,GithubIssues056.Entry> cache=new LinkedHashMap<>();
 static String request(String text){Matcher m=Pattern.compile("(?iu)(?:(?:sprawdź|sprawdz|pokaż|pokaz)\\s+(?:języki|jezyki)(?:\\s+programowania)?\\s+(?:w\\s+)?repozytorium|z\\s+jakich\\s+(?:języków|jezykow)\\s+korzysta\\s+repozytorium)\\s+"+REPO+"[?!]?").matcher(text.trim());return m.matches()?m.group(1):null;}
 static JSONObject parse(byte[] raw,String repo)throws Exception{
  GithubLicense057.repoCheck(repo);if(raw.length>CAP)throw new IOException("limit");JSONObject r=new JSONObject(new String(raw,StandardCharsets.UTF_8));if(r.length()==0||r.length()>100)throw new IOException("languages");Map<String,Long> values=new HashMap<>();long total=0;
  Iterator<String> keys=r.keys();while(keys.hasNext()){String name=keys.next();Object n=r.get(name);if(!name.matches("[A-Za-z0-9][A-Za-z0-9 .#+_()/-]{0,59}")||!(n instanceof Integer||n instanceof Long))throw new IOException("language");long num=((Number)n).longValue();if(num<=0||num>1000000000000L)throw new IOException("language");values.put(name,num);total+=num;}
  List<String> rows=new ArrayList<>(values.keySet());rows.sort((x,y)->{int cmp=Long.compare(values.get(y),values.get(x));if(cmp!=0)return cmp;cmp=x.toLowerCase(Locale.ROOT).compareTo(y.toLowerCase(Locale.ROOT));return cmp==0?x.compareTo(y):cmp;});
  StringBuilder detail=new StringBuilder();for(int i=0;i<Math.min(8,rows.size());i++){if(i>0)detail.append("; ");String name=rows.get(i);long n=values.get(name),tenths=(n*1000+total/2)/total;detail.append(name).append(": ").append(n).append(" B (").append(tenths/10).append(".").append(tenths%10).append("%)");}
  if(rows.size()>8)detail.append("; pozostałych języków: ").append(rows.size()-8);
  detail.append(". Łącznie ").append(total).append(" B kodu klasyfikowanego przez GitHub; nie liczba linii, nie ocena jakości. Nie pobierałem kodu.");
  String url="https://github.com/"+repo;PublicWeb.validate(new URI(url));
  return new JSONObject().put("query",repo).put("links",new JSONArray().put(new JSONObject().put("label","Języki według GitHub").put("url",url).put("snippet",detail.toString()))).put("provider","GitHub — statystyka języków publicznego repozytorium").put("scope","languages");
 }
 static synchronized JSONObject run(String repo)throws Exception{
  GithubLicense057.repoCheck(repo);String key=repo.toLowerCase(Locale.ROOT);long now=android.os.SystemClock.elapsedRealtime();GithubIssues056.Entry old=cache.get(key);
  if(old!=null&&now-old.at<60000){JSONObject result=new JSONObject(old.result);result.put("provider",result.getString("provider")+" (zapisany odczyt, bez ponownego łączenia)");return result;}
  PublicWeb.checkCooldown(HOST);HttpsURLConnection c=(HttpsURLConnection)new URL("https://"+HOST+"/repos/"+repo+"/languages").openConnection(Proxy.NO_PROXY);c.setInstanceFollowRedirects(false);c.setUseCaches(false);c.setConnectTimeout(18000);c.setReadTimeout(18000);c.setRequestMethod("GET");c.setRequestProperty("Accept","application/vnd.github+json");c.setRequestProperty("Accept-Encoding","identity");c.setRequestProperty("User-Agent","BobAI/0.59 public language metadata");
  try{int code=c.getResponseCode();if(code==429||code==403&&"0".equals(c.getHeaderField("X-RateLimit-Remaining")))PublicWeb.rateLimit(HOST,c.getHeaderField("Retry-After"));
   String type=c.getContentType(),enc=c.getHeaderField("Content-Encoding");if(code!=200)throw new IOException("HTTP "+code);if(type==null||!type.toLowerCase(Locale.ROOT).startsWith("application/json")||enc!=null&&!enc.equalsIgnoreCase("identity"))throw new IOException("format");
   JSONObject result;try(InputStream in=c.getInputStream()){result=parse(ArtifactPhoto.readBounded(in,CAP),repo);}
   if(cache.size()>=8)cache.remove(cache.keySet().iterator().next());cache.put(key,new GithubIssues056.Entry(android.os.SystemClock.elapsedRealtime(),result.toString()));return result;
  }finally{c.disconnect();}
 }
}
