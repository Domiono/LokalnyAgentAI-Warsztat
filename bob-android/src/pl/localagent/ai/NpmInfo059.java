package pl.localagent.ai;
import java.io.*;
import java.net.*;
import java.nio.charset.StandardCharsets;
import java.util.*;
import java.util.regex.*;
import javax.net.ssl.HttpsURLConnection;
import org.json.*;
final class NpmInfo059{
 static final String HOST="registry.npmjs.org",NAME="(?:@[a-z0-9][a-z0-9._-]{0,39}/)?[a-z0-9][a-z0-9._-]{0,79}";static final int CAP=512*1024;
 static final LinkedHashMap<String,GithubIssues056.Entry> cache=new LinkedHashMap<>();
 static String request(String text){Matcher m=Pattern.compile("(?iu)(?:sprawdź|sprawdz|pokaż|pokaz)\\s+(?:zależności\\s+pakietu|zaleznosci\\s+pakietu|paczkę|paczke|bibliotekę|biblioteke|pakiet(?=\\s+@))\\s+("+NAME+")\\s+w\\s+npm[?!]?").matcher(text.trim());return m.matches()?m.group(1):null;}
 static String check(String name)throws Exception{if(!name.matches(NAME)||name.contains("..")||Pattern.compile("secret|credential|password|token|private[_-]?key",Pattern.CASE_INSENSITIVE).matcher(name).find())throw new IOException("package");return name;}
 static String encoded(String name){return name.replace("@","%40").replace("/","%2F");}
 static JSONObject parse(byte[] raw,String name)throws Exception{
  String key=check(name);if(raw.length>CAP)throw new IOException("limit");JSONObject d=new JSONObject(new String(raw,StandardCharsets.UTF_8));if(!key.equals(d.get("name")))throw new IOException("metadata");Object v=d.get("version");
  if(!(v instanceof String)||((String)v).length()>80||!((String)v).matches("[0-9]+\\.[0-9]+\\.[0-9]+(?:-[A-Za-z0-9.-]+)?(?:\\+[A-Za-z0-9.-]+)?"))throw new IOException("version");
  JSONObject engines=d.has("engines")?d.getJSONObject("engines"):new JSONObject();Object r=engines.opt("node");String req;if(r==null||r==JSONObject.NULL||"".equals(r))req="nie podano";else if(r instanceof String&&((String)r).matches("[0-9A-Za-z .<>=!~,*+()_^|xX-]{1,120}"))req=(String)r;else throw new IOException("node");
  String[] keys={"dependencies","peerDependencies","optionalDependencies"};int[] counts=new int[3];for(int i=0;i<3;i++){JSONObject x=d.has(keys[i])?d.getJSONObject(keys[i]):new JSONObject();if(x.length()>1000)throw new IOException("dependencies");counts[i]=x.length();}
  Object dep=d.opt("deprecated");if(dep!=null&&dep!=JSONObject.NULL&&!(dep instanceof String))throw new IOException("deprecated");String note=dep instanceof String&&!((String)dep).isEmpty()?"oznaczone jako przestarzałe":"brak deklaracji deprecated";
  String detail="Wersja z tagu latest: "+v+"; wymagany Node.js: "+req+"; zależności: "+counts[0]+", peer: "+counts[1]+", opcjonalne: "+counts[2]+"; "+note+". Metadane wydawcy, nie ocena bezpieczeństwa ani zgodności urządzenia. Nie pobieram ani nie instaluję paczki.";
  String url="https://"+HOST+"/"+encoded(key)+"/latest";PublicWeb.validate(new URI(url));
  return new JSONObject().put("query",key).put("links",new JSONArray().put(new JSONObject().put("label","Pakiet "+key).put("url",url).put("snippet",detail))).put("provider","npm — publiczne metadane tagu latest").put("scope","npm");
 }
 static synchronized JSONObject run(String name)throws Exception{
  String key=check(name);long now=android.os.SystemClock.elapsedRealtime();GithubIssues056.Entry old=cache.get(key);
  if(old!=null&&now-old.at<60000){JSONObject result=new JSONObject(old.result);result.put("provider",result.getString("provider")+" (zapisany odczyt, bez ponownego łączenia)");return result;}
  PublicWeb.checkCooldown(HOST);HttpsURLConnection c=(HttpsURLConnection)new URL("https://"+HOST+"/"+encoded(key)+"/latest").openConnection(Proxy.NO_PROXY);c.setInstanceFollowRedirects(false);c.setUseCaches(false);c.setConnectTimeout(18000);c.setReadTimeout(18000);c.setRequestMethod("GET");c.setRequestProperty("Accept","application/json");c.setRequestProperty("Accept-Encoding","identity");c.setRequestProperty("User-Agent","BobAI/0.59 public npm metadata");
  try{int code=c.getResponseCode();if(code==429)PublicWeb.rateLimit(HOST,c.getHeaderField("Retry-After"));
   String type=c.getContentType(),enc=c.getHeaderField("Content-Encoding");if(code!=200||type==null||!type.toLowerCase(Locale.ROOT).startsWith("application/json")||enc!=null&&!enc.equalsIgnoreCase("identity"))throw new IOException("response");
   JSONObject result;try(InputStream in=c.getInputStream()){result=parse(ArtifactPhoto.readBounded(in,CAP),name);}
   if(cache.size()>=8)cache.remove(cache.keySet().iterator().next());cache.put(key,new GithubIssues056.Entry(android.os.SystemClock.elapsedRealtime(),result.toString()));return result;
  }finally{c.disconnect();}
 }
}
