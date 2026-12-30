package pl.localagent.ai;
import java.io.*;
import java.net.*;
import java.nio.charset.StandardCharsets;
import java.util.*;
import java.util.regex.*;
import javax.net.ssl.HttpsURLConnection;
import org.json.*;
final class GithubCommits057{
 static final String HOST=GithubIssues056.HOST,REPO=GithubIssues056.REPO,BRANCH="[A-Za-z0-9][A-Za-z0-9_./-]{0,80}";static final int CAP=GithubIssues056.CAP;
 static final LinkedHashMap<String,GithubIssues056.Entry> cache=new LinkedHashMap<>();
 static String[] request(String text){Matcher m=Pattern.compile("(?iu)(?:sprawdź|sprawdz|pokaż|pokaz)\\s+(?:ostatnie\\s+)?(?:commity|zmiany)\\s+(?:w\\s+)?repozytorium\\s+"+REPO+"(?:\\s+(?:na\\s+)?(?:gałęzi|galezi)\\s+("+BRANCH+"))?[?!]?").matcher(text.trim());return m.matches()?new String[]{m.group(1),m.group(2)==null?"":m.group(2)}:null;}
 static void check(String repo,String branch)throws IOException{GithubLicense057.repoCheck(repo);if(!branch.isEmpty()&&(!branch.matches(BRANCH)||branch.contains("..")||branch.endsWith("/")||branch.contains("//")||branch.toLowerCase(Locale.ROOT).matches(".*(?:secret|credential|password|token|private[_-]?key).*")))throw new IOException("branch");}
 static JSONObject parse(byte[] raw,String repo,String branch)throws Exception{
  if(raw.length>CAP)throw new IOException("limit");JSONArray data=new JSONArray(new String(raw,StandardCharsets.UTF_8));if(data.length()>5)throw new IOException("records");
  JSONArray links=new JSONArray();Set<String> seen=new HashSet<>();
  for(int i=0;i<data.length();i++)try{
   JSONObject r=data.getJSONObject(i),c=r.getJSONObject("commit");String sha=r.getString("sha"),url=r.getString("html_url"),date=c.getJSONObject("committer").getString("date");
   if(!sha.matches("[0-9a-f]{40}")||!date.matches("\\d{4}-\\d{2}-\\d{2}T\\d{2}:\\d{2}:\\d{2}Z"))continue;
   URI uri=new URI(url);PublicWeb.validate(uri);if(!"github.com".equals(uri.getHost())||!uri.getRawPath().equalsIgnoreCase("/"+repo+"/commit/"+sha)||!seen.add(sha))continue;
   String title=ProjectReadPolicy.scrub(c.getString("message").split("\\R",2)[0]).trim().replaceAll("\\s+"," ");if(title.isEmpty())continue;title=title.substring(0,Math.min(120,title.length()));
   links.put(new JSONObject().put("label",sha.substring(0,8)+" — "+title).put("url",url).put("snippet","Data committera: "+date+". Tylko publiczny opis commitu, nie zawartość kodu."));
  }catch(Exception ignored){}
  if(links.length()==0)throw new IOException("no confirmed commits");
  return new JSONObject().put("query",repo+" — "+(branch.isEmpty()?"domyślna gałąź":branch)).put("links",links).put("provider","GitHub — ostatnie publiczne commity (maks. 5)").put("scope","commits");
 }
 static synchronized JSONObject run(String repo,String branch)throws Exception{
  check(repo,branch);String key=repo.toLowerCase(Locale.ROOT)+"|"+branch;long now=android.os.SystemClock.elapsedRealtime();GithubIssues056.Entry old=cache.get(key);
  if(old!=null&&now-old.at<60000){JSONObject result=new JSONObject(old.result);result.put("provider",result.getString("provider")+" (zapisany odczyt, bez ponownego łączenia)");return result;}
  PublicWeb.checkCooldown(HOST);HttpsURLConnection c=(HttpsURLConnection)new URL("https://"+HOST+"/repos/"+repo+"/commits?per_page=5"+(branch.isEmpty()?"":"&sha="+URLEncoder.encode(branch,"UTF-8"))).openConnection(Proxy.NO_PROXY);c.setInstanceFollowRedirects(false);c.setUseCaches(false);c.setConnectTimeout(18000);c.setReadTimeout(18000);c.setRequestMethod("GET");c.setRequestProperty("Accept","application/vnd.github+json");c.setRequestProperty("Accept-Encoding","identity");c.setRequestProperty("User-Agent","BobAI/0.57 public commit metadata");
  try{int code=c.getResponseCode();if(code==429||code==403&&"0".equals(c.getHeaderField("X-RateLimit-Remaining")))PublicWeb.rateLimit(HOST,c.getHeaderField("Retry-After"));
   String type=c.getContentType(),enc=c.getHeaderField("Content-Encoding");if(code!=200)throw new IOException("HTTP "+code);if(type==null||!type.toLowerCase(Locale.ROOT).startsWith("application/json")||enc!=null&&!enc.equalsIgnoreCase("identity"))throw new IOException("format");
   JSONObject result;try(InputStream in=c.getInputStream()){result=parse(ArtifactPhoto.readBounded(in,CAP),repo,branch);}
   if(cache.size()>=8)cache.remove(cache.keySet().iterator().next());cache.put(key,new GithubIssues056.Entry(android.os.SystemClock.elapsedRealtime(),result.toString()));return result;
  }finally{c.disconnect();}
 }
}
