package pl.localagent.ai;
import java.io.*;
import java.net.*;
import java.nio.charset.StandardCharsets;
import java.util.*;
import java.util.regex.*;
import javax.net.ssl.HttpsURLConnection;
import org.json.*;
final class PypiInfo059 {
 static final String HOST="pypi.org",NAME="[A-Za-z0-9][A-Za-z0-9._-]{0,79}";static final int CAP=512*1024;
 static final LinkedHashMap<String,GithubIssues056.Entry> cache=new LinkedHashMap<>();
 static String request(String text){Matcher m=Pattern.compile("(?iu)(?:sprawdź|sprawdz|pokaż|pokaz)\\s+(?:dystrybucje\\s+pakietu|pliki\\s+pakietu|paczkę|paczke|bibliotekę|biblioteke)\\s+("+NAME+")\\s+w\\s+PyPI[?!]?").matcher(text.trim());return m.matches()?m.group(1):null;}
 static String check(String name)throws Exception{if(!name.matches(NAME)||name.contains("..")||Pattern.compile("secret|credential|password|token|private[_-]?key",Pattern.CASE_INSENSITIVE).matcher(name).find())throw new IOException("package");return name.replaceAll("[-_.]+","-").toLowerCase(Locale.ROOT);}
 static JSONObject parse(byte[] raw,String name)throws Exception{
  String key=check(name);if(raw.length>CAP)throw new IOException("limit");JSONObject d=new JSONObject(new String(raw,StandardCharsets.UTF_8)),info=d.getJSONObject("info");Object n=info.get("name"),v=info.get("version"),r=info.opt("requires_python");
  if(!(n instanceof String)||!check((String)n).equals(key)||!(v instanceof String)||!((String)v).matches("[A-Za-z0-9][A-Za-z0-9._+!-]{0,79}"))throw new IOException("metadata");
  String req;if(r==null||r==JSONObject.NULL||"".equals(r))req="nie podano";else if(r instanceof String&&((String)r).matches("[0-9A-Za-z .<>=!~,*+()_-]{1,120}"))req=(String)r;else throw new IOException("requires");
  JSONArray urls=d.getJSONArray("urls");if(urls.length()>300)throw new IOException("files");int wheels=0,sdist=0,yanked=0,unknown=0;
  for(int i=0;i<urls.length();i++){JSONObject u=urls.optJSONObject(i);if(u==null||!(u.opt("yanked") instanceof Boolean)){unknown++;continue;}if(u.getBoolean("yanked")){yanked++;continue;}String t=u.optString("packagetype","");if(t.equals("bdist_wheel"))wheels++;else if(t.equals("sdist"))sdist++;else unknown++;}
  String detail="Wersja według PyPI: "+v+"; wymagany Python: "+req+"; aktywne pliki wheel: "+wheels+"; archiwa źródłowe: "+sdist+"; wycofane: "+yanked+"; inne lub niepotwierdzone: "+unknown+". Metadane wydawcy, nie ocena bezpieczeństwa ani zgodności urządzenia. Niczego nie instaluję ani nie pobieram paczki.";
  String url="https://pypi.org/project/"+key+"/";PublicWeb.validate(new URI(url));
  return new JSONObject().put("query",key).put("links",new JSONArray().put(new JSONObject().put("label","Pakiet "+n).put("url",url).put("snippet",detail))).put("provider","PyPI — metadane publicznego wydania").put("scope","pypi");
 }
 static synchronized JSONObject run(String name)throws Exception{
  String key=check(name);long now=android.os.SystemClock.elapsedRealtime();GithubIssues056.Entry old=cache.get(key);
  if(old!=null&&now-old.at<60000){JSONObject result=new JSONObject(old.result);result.put("provider",result.getString("provider")+" (zapisany odczyt, bez ponownego łączenia)");return result;}
  PublicWeb.checkCooldown(HOST);HttpsURLConnection c=(HttpsURLConnection)new URL("https://"+HOST+"/pypi/"+key+"/json").openConnection(Proxy.NO_PROXY);c.setInstanceFollowRedirects(false);c.setUseCaches(false);c.setConnectTimeout(18000);c.setReadTimeout(18000);c.setRequestMethod("GET");c.setRequestProperty("Accept","application/json");c.setRequestProperty("Accept-Encoding","identity");c.setRequestProperty("User-Agent","BobAI/0.59 public PyPI metadata");
  try{int code=c.getResponseCode();if(code==429)PublicWeb.rateLimit(HOST,c.getHeaderField("Retry-After"));
   String type=c.getContentType(),enc=c.getHeaderField("Content-Encoding");if(code!=200||type==null||!type.toLowerCase(Locale.ROOT).startsWith("application/json")||enc!=null&&!enc.equalsIgnoreCase("identity"))throw new IOException("response");
   JSONObject result;try(InputStream in=c.getInputStream()){result=parse(ArtifactPhoto.readBounded(in,CAP),name);}
   if(cache.size()>=8)cache.remove(cache.keySet().iterator().next());cache.put(key,new GithubIssues056.Entry(android.os.SystemClock.elapsedRealtime(),result.toString()));return result;
  }finally{c.disconnect();}
 }
}
