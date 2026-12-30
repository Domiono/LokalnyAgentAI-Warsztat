package pl.localagent.ai;
import java.io.*;
import java.net.*;
import java.nio.charset.StandardCharsets;
import java.util.*;
import java.util.regex.*;
import javax.net.ssl.HttpsURLConnection;
import org.json.*;
final class GithubTree058 {
 static final String HOST=GithubIssues056.HOST,REPO=GithubIssues056.REPO,SEG="[A-Za-z0-9_.-]{1,80}",PATH=SEG+"(?:/"+SEG+"){0,5}";static final int CAP=GithubIssues056.CAP;
 static final LinkedHashMap<String,Object[]> cache=new LinkedHashMap<>();
 static boolean safe(String s){if(s==null||!s.matches(PATH)||Pattern.compile("(?:^|/)(?:\\.env(?:\\.|$)|id_rsa|id_ed25519)|secret|credential|password|token|private[_-]?key",Pattern.CASE_INSENSITIVE).matcher(s).find())return false;for(String p:s.split("/"))if(p.equals(".")||p.equals(".."))return false;return true;}
 static String[] request(String text){Matcher m=Pattern.compile("(?iu)(?:pokaż|pokaz|wyświetl|wyswietl|wymień|wymien)\\s+(?:pliki|foldery|zawartość|zawartosc)\\s+(?:w\\s+)?repozytorium\\s+"+REPO+"(?:\\s+w\\s+folderze\\s+("+PATH+"))?[?!]?").matcher(text.trim());return m.matches()?new String[]{m.group(1),m.group(2)==null?"":m.group(2)}:null;}
 static final class Row{final String k,n;final long size;Row(String k,String n,long size){this.k=k;this.n=n;this.size=size;}}
 static String parse(byte[] raw,String repo,String folder)throws Exception{
  if(raw.length>CAP)throw new IOException("limit");JSONArray arr=new JSONArray(new String(raw,StandardCharsets.UTF_8));if(arr.length()>1000)throw new IOException("limit");List<Row> rows=new ArrayList<>();Set<String> seen=new HashSet<>();
  for(int i=0;i<arr.length();i++){JSONObject r=arr.optJSONObject(i);if(r==null)continue;Object rawName=r.opt("name"),rawPath=r.opt("path"),rawType=r.opt("type"),rawSize=r.opt("size");if(!(rawName instanceof String)||!(rawPath instanceof String)||!(rawType instanceof String)||!(rawSize instanceof Integer||rawSize instanceof Long))continue;String n=(String)rawName,k=(String)rawType;long size=((Number)rawSize).longValue();if(!n.matches(SEG)||!safe(n)||!rawPath.equals((folder.isEmpty()?"":folder+"/")+n)||!Arrays.asList("file","dir").contains(k)||size<0||!r.isNull("submodule_git_url")||!r.isNull("target")||!seen.add(n))continue;rows.add(new Row(k,n,size));}
  rows.sort(Comparator.comparing((Row r)->!r.k.equals("dir")).thenComparing(r->r.n.toLowerCase(Locale.ROOT)).thenComparing(r->r.n));int limit=Math.min(20,rows.size());StringBuilder s=new StringBuilder("GitHub — publiczna zawartość katalogu "+repo+"/"+(folder.isEmpty()?"(główny)":folder)+" (domyślna gałąź).\nPokazuję "+limit+" z "+arr.length()+" zwróconych pozycji; filtry i limit 20. Nie pobrałem treści plików.");for(int i=0;i<limit;i++){Row row=rows.get(i);s.append("\n").append(row.k.equals("dir")?"Folder: "+row.n+"/":"Plik: "+row.n+" ("+row.size+" B)");}return s.append("\nŹródło: https://github.com/").append(repo).toString();
 }
 static synchronized String run(String repo,String folder)throws Exception{
  GithubLicense057.repoCheck(repo);if(!folder.isEmpty()&&!safe(folder))throw new IOException("invalid path");String key=repo.toLowerCase(Locale.ROOT)+"|"+folder;long now=android.os.SystemClock.elapsedRealtime();Object[] old=cache.get(key);if(old!=null&&now-(Long)old[0]<60000)return (String)old[1]+"\nZapisany odczyt, bez ponownego łączenia.";
  PublicWeb.checkCooldown(HOST);HttpsURLConnection c=(HttpsURLConnection)new URL("https://"+HOST+"/repos/"+repo+"/contents"+(folder.isEmpty()?"":"/"+folder)).openConnection(Proxy.NO_PROXY);c.setInstanceFollowRedirects(false);c.setUseCaches(false);c.setConnectTimeout(18000);c.setReadTimeout(18000);c.setRequestMethod("GET");c.setRequestProperty("Accept","application/vnd.github+json");c.setRequestProperty("Accept-Encoding","identity");c.setRequestProperty("User-Agent","BobAI/0.58 public directory metadata");
  try{int code=c.getResponseCode();if(code==429||code==403&&"0".equals(c.getHeaderField("X-RateLimit-Remaining")))PublicWeb.rateLimit(HOST,c.getHeaderField("Retry-After"));String type=c.getContentType(),enc=c.getHeaderField("Content-Encoding");if(code!=200||type==null||!type.toLowerCase(Locale.ROOT).startsWith("application/json")||enc!=null&&!enc.equalsIgnoreCase("identity"))throw new IOException("response");String answer;try(InputStream in=c.getInputStream()){answer=parse(ArtifactPhoto.readBounded(in,CAP),repo,folder);}if(cache.size()>=8)cache.remove(cache.keySet().iterator().next());cache.put(key,new Object[]{android.os.SystemClock.elapsedRealtime(),answer});return answer;}finally{c.disconnect();}
 }
}
