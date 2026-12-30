package pl.localagent.ai;
import java.io.*;
import java.net.*;
import java.nio.charset.StandardCharsets;
import java.util.*;
import java.util.regex.*;
import javax.net.ssl.HttpsURLConnection;
import org.json.*;
final class PackageRegistry056{
 static final int CAP=2*1024*1024;
 static final LinkedHashMap<String,Entry> cache=new LinkedHashMap<>();
 static final class Result{final String text,url;Result(String t,String u){text=t;url=u;}}
 static final class Entry{final long at;final Result result;Entry(long at,Result r){this.at=at;result=r;}}
 static String[] request(String text){Matcher m=Pattern.compile("(?iu)(?:sprawdź|sprawdz|pokaż|pokaz)\\s+(?:wersję\\s+|wersje\\s+|metadane\\s+)?pakietu?\\s+([A-Za-z0-9][A-Za-z0-9_.-]{0,79})\\s+w\\s+(PyPI|npm)[?!]?").matcher(text.trim());if(!m.matches())return null;String n=m.group(1);return allowed(n)?new String[]{m.group(2).toLowerCase(Locale.ROOT),n}:null;}
 static boolean allowed(String n){return n.matches("[A-Za-z0-9][A-Za-z0-9_.-]{0,79}")&&!n.contains("..")&&!n.toLowerCase(Locale.ROOT).matches(".*(?:secret|credential|password|token|private_key).*");}
 static String canonical(String registry,String n){return (registry.equals("pypi")?n.replaceAll("[-_.]+","-"):n).toLowerCase(Locale.ROOT);}
 static String field(Object v,String pattern){return v instanceof String&&((String)v).matches(pattern)?(String)v:"niepotwierdzone";}
 static Result parse(byte[] raw,String registry,String name)throws Exception{
  if(raw.length>CAP)throw new IOException("limit");JSONObject d=new JSONObject(new String(raw,StandardCharsets.UTF_8));Object got,version;String req,lic,platform,url;
  if(registry.equals("pypi")){
   JSONObject info=d.optJSONObject("info");if(info==null)throw new IOException("missing");
   got=info.opt("name");version=info.opt("version");req=field(info.opt("requires_python"),"[A-Za-z0-9.!=<>~,* +_-]{1,80}");Object expression=info.opt("license_expression");lic=field(expression instanceof String&&!((String)expression).isEmpty()?expression:info.opt("license"),"[A-Za-z0-9.() +_-]{1,80}");platform="Python";url="https://pypi.org/project/"+canonical(registry,name)+"/";
  }else{
   got=d.opt("name");version=d.opt("version");JSONObject engines=d.optJSONObject("engines");req=field(engines==null?null:engines.opt("node"),"[A-Za-z0-9.!=<>~^|,* +_-]{1,80}");lic=field(d.opt("license"),"[A-Za-z0-9.() +_-]{1,80}");platform="Node.js";url="https://www.npmjs.com/package/"+canonical(registry,name);
  }
  if(!(got instanceof String)||!((String)got).matches("[A-Za-z0-9][A-Za-z0-9_.-]{0,79}")||!canonical(registry,(String)got).equals(canonical(registry,name)))throw new IOException("identity");
  if(!(version instanceof String)||!((String)version).matches("[A-Za-z0-9][A-Za-z0-9.+!_-]{0,79}"))throw new IOException("version");
  PublicWeb.validate(new URI(url));
  return new Result("Pakiet "+got+" — "+(registry.equals("pypi")?"PyPI":"npm (tag latest)")+": wersja "+version+".\nDeklarowane wymagania "+platform+": "+req+"; licencja: "+lic+".\nŹródło rejestru: "+url+"\nTo metadane od wydawcy, nie ocena bezpieczeństwa, licencji ani kompatybilności z Twoim projektem. Niczego nie instalowałem.",url);
 }
 static synchronized Result run(String registry,String name)throws Exception{
  if(!(registry.equals("pypi")||registry.equals("npm"))||!allowed(name))throw new IOException("name");String n=canonical(registry,name),key=registry+":"+n;long now=android.os.SystemClock.elapsedRealtime();Entry old=cache.get(key);
  if(old!=null&&now-old.at<60000)return new Result(old.result.text+"\nWynik zapisany w tej sesji, bez ponownego połączenia.",old.result.url);
  String host=registry.equals("pypi")?"pypi.org":"registry.npmjs.org",path=registry.equals("pypi")?"/pypi/"+n+"/json":"/"+n+"/latest";PublicWeb.checkCooldown(host);
  HttpsURLConnection c=(HttpsURLConnection)new URL("https://"+host+path).openConnection(Proxy.NO_PROXY);c.setInstanceFollowRedirects(false);c.setUseCaches(false);c.setConnectTimeout(18000);c.setReadTimeout(18000);c.setRequestMethod("GET");c.setRequestProperty("Accept","application/json");c.setRequestProperty("Accept-Encoding","identity");c.setRequestProperty("User-Agent","BobAI/0.56 public metadata");
  try{
   int code=c.getResponseCode();if(code==429)PublicWeb.rateLimit(host,c.getHeaderField("Retry-After"));if(code!=200)throw new IOException("Publiczny rejestr zwrócił HTTP "+code+".");
   String type=c.getContentType(),enc=c.getHeaderField("Content-Encoding");if(type==null||!type.toLowerCase(Locale.ROOT).startsWith("application/json")||enc!=null&&!enc.equalsIgnoreCase("identity"))throw new IOException("format");
   Result result;try(InputStream in=c.getInputStream()){result=parse(ArtifactPhoto.readBounded(in,CAP),registry,name);}
   if(cache.size()>=8)cache.remove(cache.keySet().iterator().next());cache.put(key,new Entry(android.os.SystemClock.elapsedRealtime(),result));return result;
  }finally{c.disconnect();}
 }
}
