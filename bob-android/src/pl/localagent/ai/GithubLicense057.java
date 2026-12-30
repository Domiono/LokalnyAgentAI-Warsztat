package pl.localagent.ai;
import java.io.*;
import java.net.*;
import java.nio.charset.StandardCharsets;
import java.util.*;
import java.util.regex.*;
import javax.net.ssl.HttpsURLConnection;
import org.json.*;
final class GithubLicense057{
 static final String HOST=GithubIssues056.HOST,REPO=GithubIssues056.REPO;static final int CAP=GithubIssues056.CAP;
 static final LinkedHashMap<String,GithubIssues056.Entry> cache=new LinkedHashMap<>();
 static String request(String text){Matcher m=Pattern.compile("(?iu)(?:sprawdź|sprawdz|pokaż|pokaz)\\s+(?:licencję|licencje|licencja)\\s+(?:w\\s+)?repozytorium\\s+"+REPO+"[?!]?").matcher(text.trim());return m.matches()?m.group(1):null;}
 static void repoCheck(String repo)throws IOException{if(!repo.matches(REPO)||repo.contains("..")||repo.toLowerCase(Locale.ROOT).matches(".*(?:secret|credential|password|token|private[_-]?key).*"))throw new IOException("repo");}
 static JSONObject parse(byte[] raw,String repo)throws Exception{
  if(raw.length>CAP)throw new IOException("limit");JSONObject r=new JSONObject(new String(raw,StandardCharsets.UTF_8));JSONObject license=r.optJSONObject("license");Object u=r.opt("html_url"),n=r.opt("path");
  if(license==null||!(u instanceof String)||!(n instanceof String)||!"file".equals(r.opt("type")))throw new IOException("license");
  Object sid=license.opt("spdx_id");String name=(String)n,url=(String)u;if(!(sid instanceof String)||!name.matches("[A-Za-z0-9_.-]{1,120}")||!((String)sid).matches("[A-Za-z0-9][A-Za-z0-9_.+-]{0,80}"))throw new IOException("license");
  String spdx=(String)sid;URI uri=new URI(url);PublicWeb.validate(uri);if(!"github.com".equals(uri.getHost())||!uri.getRawPath().toLowerCase(Locale.ROOT).startsWith(("/"+repo+"/blob/").toLowerCase(Locale.ROOT))||!uri.getRawPath().endsWith("/"+name))throw new IOException("link");
  String label="Licencja: "+("NOASSERTION".equals(spdx)?"nierozpoznana (NOASSERTION)":spdx);
  return new JSONObject().put("query",repo).put("links",new JSONArray().put(new JSONObject().put("label",label).put("url",url).put("snippet","Identyfikator wykryty przez GitHub dla tego pliku. To nie jest weryfikacja praw do wszystkich zasobów ani zgodności zastosowania. Nie importowałem kodu."))).put("provider","GitHub — metadane licencji publicznego repozytorium").put("scope","license");
 }
 static synchronized JSONObject run(String repo)throws Exception{
  repoCheck(repo);String key=repo.toLowerCase(Locale.ROOT);long now=android.os.SystemClock.elapsedRealtime();GithubIssues056.Entry old=cache.get(key);
  if(old!=null&&now-old.at<60000){JSONObject result=new JSONObject(old.result);result.put("provider",result.getString("provider")+" (zapisany odczyt, bez ponownego łączenia)");return result;}
  PublicWeb.checkCooldown(HOST);HttpsURLConnection c=(HttpsURLConnection)new URL("https://"+HOST+"/repos/"+repo+"/license").openConnection(Proxy.NO_PROXY);c.setInstanceFollowRedirects(false);c.setUseCaches(false);c.setConnectTimeout(18000);c.setReadTimeout(18000);c.setRequestMethod("GET");c.setRequestProperty("Accept","application/vnd.github+json");c.setRequestProperty("Accept-Encoding","identity");c.setRequestProperty("User-Agent","BobAI/0.57 public license metadata");
  try{int code=c.getResponseCode();if(code==429||code==403&&"0".equals(c.getHeaderField("X-RateLimit-Remaining")))PublicWeb.rateLimit(HOST,c.getHeaderField("Retry-After"));
   String type=c.getContentType(),enc=c.getHeaderField("Content-Encoding");if(code!=200)throw new IOException("HTTP "+code);if(type==null||!type.toLowerCase(Locale.ROOT).startsWith("application/json")||enc!=null&&!enc.equalsIgnoreCase("identity"))throw new IOException("format");
   JSONObject result;try(InputStream in=c.getInputStream()){result=parse(ArtifactPhoto.readBounded(in,CAP),repo);}
   if(cache.size()>=8)cache.remove(cache.keySet().iterator().next());cache.put(key,new GithubIssues056.Entry(android.os.SystemClock.elapsedRealtime(),result.toString()));return result;
  }finally{c.disconnect();}
 }
}
