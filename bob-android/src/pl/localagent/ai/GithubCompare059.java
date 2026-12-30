package pl.localagent.ai;
import java.io.*;
import java.net.*;
import java.nio.charset.StandardCharsets;
import java.util.*;
import java.util.regex.*;
import javax.net.ssl.HttpsURLConnection;
import org.json.*;
final class GithubCompare059 {
 static final String HOST=GithubIssues056.HOST,REPO=GithubIssues056.REPO,SHA="([0-9a-f]{40})";static final int CAP=GithubIssues056.CAP;
 static final LinkedHashMap<String,GithubIssues056.Entry> cache=new LinkedHashMap<>();
 static String[] request(String text){Matcher m=Pattern.compile("(?iu)(?:porównaj|porownaj)\\s+(?:commity|rewizje)\\s+w\\s+repozytorium\\s+"+REPO+"\\s+"+SHA+"\\s+(?:z\\s+)?"+SHA+"[?!]?").matcher(text.trim());return m.matches()?new String[]{m.group(1),m.group(2),m.group(3)}:null;}
 static void check(String repo,String base,String head)throws Exception{GithubLicense057.repoCheck(repo);if(!base.matches("(?i)[a-f0-9]{40}")||!head.matches("(?i)[a-f0-9]{40}"))throw new IOException("revision");}
 static long count(JSONObject r,String k)throws Exception{Object x=r.get(k);if(!(x instanceof Integer||x instanceof Long))throw new IOException("count");long n=((Number)x).longValue();if(n<0||n>10000000)throw new IOException("count");return n;}
 static JSONObject parse(byte[] raw,String repo,String base,String head)throws Exception{
  check(repo,base,head);if(raw.length>CAP)throw new IOException("limit");JSONObject r=new JSONObject(new String(raw,StandardCharsets.UTF_8));if(!base.equalsIgnoreCase(r.getJSONObject("base_commit").getString("sha")))throw new IOException("base");
  String status=r.getString("status");long a=count(r,"ahead_by"),b=count(r,"behind_by"),n=count(r,"total_commits");String expected=a>0?(b>0?"diverged":"ahead"):(b>0?"behind":"identical");if(!expected.equals(status))throw new IOException("status");
  JSONArray files=r.getJSONArray("files");if(files.length()>300)throw new IOException("files");
  StringBuilder detail=new StringBuilder("Status: ").append(status).append("; do przodu: ").append(a).append("; do tyłu: ").append(b).append("; commity według API: ").append(n).append("; pliki zwrócone: ").append(files.length()).append(" (limit API 300).");
  int shown=0;for(int i=0;i<files.length()&&shown<8;i++){JSONObject row=files.optJSONObject(i);if(row==null)continue;String name=row.optString("filename",""),state=row.optString("status","");
   if(!state.matches("added|removed|modified|renamed|copied|changed|unchanged")||!name.matches("[A-Za-z0-9_. /+-]{1,180}")||name.contains("..")||Pattern.compile("secret|credential|password|token|private[_-]?key",Pattern.CASE_INSENSITIVE).matcher(name).find())continue;
   detail.append(shown++==0?" Wybrane ścieżki: ":"; ").append(name).append(" (").append(state).append(")");}
  if(shown>0)detail.append(".");detail.append(" Nie wyświetlam treści diffów, nie zmieniam repozytorium.");
  String url="https://github.com/"+repo+"/commit/"+head.toLowerCase(Locale.ROOT);PublicWeb.validate(new URI(url));
  return new JSONObject().put("query",repo+" "+base.toLowerCase(Locale.ROOT)+" → "+head.toLowerCase(Locale.ROOT)).put("links",new JSONArray().put(new JSONObject().put("label","Commit końcowy porównania").put("url",url).put("snippet",detail.toString()))).put("provider","GitHub — porównanie dwóch publicznych rewizji").put("scope","compare");
 }
 static synchronized JSONObject run(String repo,String base,String head)throws Exception{
  check(repo,base,head);base=base.toLowerCase(Locale.ROOT);head=head.toLowerCase(Locale.ROOT);String key=repo.toLowerCase(Locale.ROOT)+"/"+base+"/"+head;long now=android.os.SystemClock.elapsedRealtime();GithubIssues056.Entry old=cache.get(key);
  if(old!=null&&now-old.at<60000){JSONObject result=new JSONObject(old.result);result.put("provider",result.getString("provider")+" (zapisany odczyt, bez ponownego łączenia)");return result;}
  PublicWeb.checkCooldown(HOST);HttpsURLConnection c=(HttpsURLConnection)new URL("https://"+HOST+"/repos/"+repo+"/compare/"+base+"..."+head).openConnection(Proxy.NO_PROXY);c.setInstanceFollowRedirects(false);c.setUseCaches(false);c.setConnectTimeout(18000);c.setReadTimeout(18000);c.setRequestMethod("GET");c.setRequestProperty("Accept","application/vnd.github+json");c.setRequestProperty("Accept-Encoding","identity");c.setRequestProperty("User-Agent","BobAI/0.59 public revision comparison");
  try{int code=c.getResponseCode();if(code==429||code==403&&"0".equals(c.getHeaderField("X-RateLimit-Remaining")))PublicWeb.rateLimit(HOST,c.getHeaderField("Retry-After"));
   String type=c.getContentType(),enc=c.getHeaderField("Content-Encoding");if(code!=200)throw new IOException("HTTP "+code);if(type==null||!type.toLowerCase(Locale.ROOT).startsWith("application/json")||enc!=null&&!enc.equalsIgnoreCase("identity"))throw new IOException("response");
   JSONObject result;try(InputStream in=c.getInputStream()){result=parse(ArtifactPhoto.readBounded(in,CAP),repo,base,head);}
   if(cache.size()>=8)cache.remove(cache.keySet().iterator().next());cache.put(key,new GithubIssues056.Entry(android.os.SystemClock.elapsedRealtime(),result.toString()));return result;
  }finally{c.disconnect();}
 }
}
