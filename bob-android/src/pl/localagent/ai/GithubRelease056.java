package pl.localagent.ai;
import java.io.*;
import java.net.*;
import java.nio.charset.StandardCharsets;
import java.util.*;
import java.util.regex.*;
import javax.net.ssl.HttpsURLConnection;
import org.json.*;
final class GithubRelease056{
 static final String HOST=GithubIssues056.HOST,REPO=GithubIssues056.REPO;static final int CAP=GithubIssues056.CAP;
 static final LinkedHashMap<String,GithubIssues056.Entry> cache=new LinkedHashMap<>();
 static String request(String text){Matcher m=Pattern.compile("(?iu)(?:sprawdź|sprawdz|pokaż|pokaz)\\s+(?:najnowsze\\s+wydanie|ostatnie\\s+wydanie|najnowszą\\s+wersję|najnowsza\\s+wersje)\\s+(?:w\\s+)?repozytorium\\s+"+REPO+"[?!]?").matcher(text.trim());return m.matches()?m.group(1):null;}
 static void repoCheck(String repo)throws IOException{if(!repo.matches(REPO)||repo.contains("..")||repo.toLowerCase(Locale.ROOT).matches(".*(?:secret|credential|password|token|private[_-]?key).*"))throw new IOException("repo");}
 static JSONObject parse(byte[] raw,String repo)throws Exception{
  if(raw.length>CAP)throw new IOException("limit");JSONObject r=new JSONObject(new String(raw,StandardCharsets.UTF_8));Object t=r.opt("tag_name"),u=r.opt("html_url"),d=r.opt("published_at");
  if(!Boolean.FALSE.equals(r.opt("draft"))||!Boolean.FALSE.equals(r.opt("prerelease"))||!(t instanceof String)||!(u instanceof String)||!(d instanceof String))throw new IOException("release");
  String tag=(String)t,url=(String)u,date=(String)d;if(!tag.matches("[A-Za-z0-9][A-Za-z0-9_.+-]{0,100}")||!date.matches("\\d{4}-\\d{2}-\\d{2}T\\d{2}:\\d{2}:\\d{2}Z"))throw new IOException("release");
  URI uri=new URI(url);PublicWeb.validate(uri);if(!"github.com".equals(uri.getHost())||!uri.getRawPath().equalsIgnoreCase("/"+repo+"/releases/tag/"+tag))throw new IOException("link");
  JSONArray assets=r.optJSONArray("assets");if(assets==null||assets.length()>200)throw new IOException("assets");
  return new JSONObject().put("query",repo).put("links",new JSONArray().put(new JSONObject().put("label","Wydanie "+tag).put("url",url).put("snippet","Opublikowane "+date+"; zadeklarowanych plików wydania: "+assets.length()+". Nie pobrałem plików ani nie sprawdziłem zgodności."))).put("provider","GitHub — najnowsze stabilne wydanie według publicznego API").put("scope","release");
 }
 static synchronized JSONObject run(String repo)throws Exception{
  repoCheck(repo);String key=repo.toLowerCase(Locale.ROOT);long now=android.os.SystemClock.elapsedRealtime();GithubIssues056.Entry old=cache.get(key);
  if(old!=null&&now-old.at<60000){JSONObject result=new JSONObject(old.result);result.put("provider",result.getString("provider")+" (zapisany odczyt, bez ponownego łączenia)");return result;}
  PublicWeb.checkCooldown(HOST);HttpsURLConnection c=(HttpsURLConnection)new URL("https://"+HOST+"/repos/"+repo+"/releases/latest").openConnection(Proxy.NO_PROXY);c.setInstanceFollowRedirects(false);c.setUseCaches(false);c.setConnectTimeout(18000);c.setReadTimeout(18000);c.setRequestMethod("GET");c.setRequestProperty("Accept","application/vnd.github+json");c.setRequestProperty("Accept-Encoding","identity");c.setRequestProperty("User-Agent","BobAI/0.56 public release metadata");
  try{int code=c.getResponseCode();if(code==429||code==403&&"0".equals(c.getHeaderField("X-RateLimit-Remaining")))PublicWeb.rateLimit(HOST,c.getHeaderField("Retry-After"));
   String type=c.getContentType(),enc=c.getHeaderField("Content-Encoding");if(code!=200)throw new IOException("HTTP "+code);if(type==null||!type.toLowerCase(Locale.ROOT).startsWith("application/json")||enc!=null&&!enc.equalsIgnoreCase("identity"))throw new IOException("format");
   JSONObject result;try(InputStream in=c.getInputStream()){result=parse(ArtifactPhoto.readBounded(in,CAP),repo);}
   if(cache.size()>=8)cache.remove(cache.keySet().iterator().next());cache.put(key,new GithubIssues056.Entry(android.os.SystemClock.elapsedRealtime(),result.toString()));return result;
  }finally{c.disconnect();}
 }
}
