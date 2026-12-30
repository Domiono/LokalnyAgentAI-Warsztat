package pl.localagent.ai;
import java.io.*;
import java.net.*;
import java.nio.charset.StandardCharsets;
import java.util.*;
import java.util.regex.*;
import javax.net.ssl.HttpsURLConnection;
import org.json.*;
final class GithubIssues056{
 static final String HOST="api.github.com",REPO="([A-Za-z0-9][A-Za-z0-9-]{0,38}/[A-Za-z0-9][A-Za-z0-9_.-]{0,79})";static final int CAP=512*1024;
 static final LinkedHashMap<String,Entry> cache=new LinkedHashMap<>();
 static final class Entry{final long at;final String result;Entry(long at,String r){this.at=at;result=r;}}
 static String[] request(String text){Matcher m=Pattern.compile("(?iu)(?:znajdź|znajdz|wyszukaj|sprawdź|sprawdz)\\s+(?:zgłoszenia|zgloszenia|błędy|bledy|issues)\\s+w\\s+repozytorium\\s+"+REPO+"\\s+(?:dotyczące|dotyczace|o)\\s+(.{2,120})[?!]?").matcher(text.trim());return m.matches()?new String[]{m.group(1),m.group(2).replaceFirst("(?<![?!])[?!]+$","").trim()}:null;}
 static String query(String repo,String terms)throws Exception{
  if(!repo.matches(REPO)||repo.contains("..")||repo.toLowerCase(Locale.ROOT).matches(".*(?:secret|credential|password|token|private_key).*"))throw new IOException("Niedozwolona nazwa repozytorium.");
  String q=PublicSearchPolicy.check(terms);if(!q.matches("[A-Za-z0-9ĄĆĘŁŃÓŚŹŻąćęłńóśźż ._-]{2,120}"))throw new IOException("Podaj zwykłe hasło, bez operatorów i kwalifikatorów.");
  for(String word:q.split(" "))if(Arrays.asList("OR","AND","NOT").contains(word.toUpperCase(Locale.ROOT))||word.startsWith("-"))throw new IOException("Podaj zwykłe hasło, bez operatorów i kwalifikatorów.");
  return "repo:"+repo+" is:issue is:public "+q+" in:title";
 }
 static JSONObject parse(byte[] raw,String repo,String terms)throws Exception{
  if(raw.length>CAP)throw new IOException("limit");JSONObject data=new JSONObject(new String(raw,StandardCharsets.UTF_8));JSONArray items=data.optJSONArray("items"),links=new JSONArray();Set<Long> seen=new HashSet<>();if(items==null)throw new IOException("response");
  for(int i=0;i<Math.min(5,items.length());i++){
   JSONObject r=items.optJSONObject(i);if(r==null||r.has("pull_request"))continue;Object rawNum=r.opt("number"),rawTitle=r.opt("title"),rawUrl=r.opt("html_url");String state=r.optString("state");
   if(!(rawNum instanceof Integer||rawNum instanceof Long)||!(rawTitle instanceof String)||!(rawUrl instanceof String)||!Arrays.asList("open","closed").contains(state))continue;long num=((Number)rawNum).longValue();if(num<=0)continue;
   String url=(String)rawUrl,title=((String)rawTitle).replaceAll("\\s+"," ").trim();
   try{URI u=new URI(url);PublicWeb.validate(u);if(!"github.com".equals(u.getHost())||!u.getRawPath().equalsIgnoreCase("/"+repo+"/issues/"+num))continue;}catch(Exception e){continue;}
   if(title.isEmpty()||!seen.add(num))continue;
   links.put(new JSONObject().put("url",url).put("label",title.substring(0,Math.min(title.length(),160))).put("snippet","Status zgłoszenia: "+(state.equals("open")?"otwarte":"zamknięte")+". Nie odczytałem treści ani rozwiązania."));
  }
  if(links.length()==0)throw new IOException("Brak potwierdzonych publicznych zgłoszeń w tym repozytorium.");
  return new JSONObject().put("query",repo+" — "+terms).put("links",links).put("provider","GitHub — publiczne zgłoszenia (tylko tytuły i status, nie kod ani rozwiązania)").put("scope","issues");
 }
 static synchronized JSONObject run(String repo,String terms)throws Exception{
  String q=query(repo,terms),key=q.toLowerCase(Locale.ROOT);long now=android.os.SystemClock.elapsedRealtime();Entry old=cache.get(key);
  if(old!=null&&now-old.at<60000){JSONObject result=new JSONObject(old.result);result.put("provider",result.getString("provider")+" (zapisany odczyt, bez ponownego łączenia)");return result;}
  PublicWeb.checkCooldown(HOST);
  URL url=new URL("https://"+HOST+"/search/issues?per_page=5&q="+URLEncoder.encode(q,"UTF-8"));
  HttpsURLConnection c=(HttpsURLConnection)url.openConnection(Proxy.NO_PROXY);c.setInstanceFollowRedirects(false);c.setUseCaches(false);c.setConnectTimeout(18000);c.setReadTimeout(18000);c.setRequestMethod("GET");c.setRequestProperty("Accept","application/vnd.github+json");c.setRequestProperty("Accept-Encoding","identity");c.setRequestProperty("User-Agent","BobAI/0.56 public issue search");
  try{
   int code=c.getResponseCode();if(code==429||code==403&&"0".equals(c.getHeaderField("X-RateLimit-Remaining")))PublicWeb.rateLimit(HOST,c.getHeaderField("Retry-After"));if(code!=200)throw new IOException("Publiczne API zwróciło HTTP "+code+".");
   String type=c.getContentType(),enc=c.getHeaderField("Content-Encoding");if(type==null||!type.toLowerCase(Locale.ROOT).startsWith("application/json")||enc!=null&&!enc.equalsIgnoreCase("identity"))throw new IOException("format");
   JSONObject result;try(InputStream in=c.getInputStream()){result=parse(ArtifactPhoto.readBounded(in,CAP),repo,terms);}
   if(cache.size()>=8)cache.remove(cache.keySet().iterator().next());cache.put(key,new Entry(android.os.SystemClock.elapsedRealtime(),result.toString()));return result;
  }finally{c.disconnect();}
 }
}
