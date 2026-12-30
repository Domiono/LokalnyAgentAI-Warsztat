package pl.localagent.ai;
import java.io.*;
import java.net.*;
import java.util.*;
import java.util.regex.*;
import java.nio.*;
import java.nio.charset.*;
import javax.net.ssl.HttpsURLConnection;
import org.json.*;

final class GithubIssueDetail060{
 static final String BAD="Nie potwierdziłem publicznego zgłoszenia i komentarzy. Podaj numer i repozytorium lub wybierz wynik wcześniejszego wyszukiwania zgłoszeń.";
 static final String HOST=GithubIssues056.HOST,REPO=GithubIssues056.REPO;
 static final int CAP=GithubIssues056.CAP;
 static final Map<String,String> ROLES=new HashMap<>();
 static{String[] a={"OWNER","właściciel","MEMBER","członek","COLLABORATOR","współpracownik","CONTRIBUTOR","kontrybutor","FIRST_TIME_CONTRIBUTOR","pierwszy wkład","FIRST_TIMER","pierwszy udział","MANNEQUIN","konto historyczne","NONE","brak deklarowanego związku"};for(int i=0;i<a.length;i+=2)ROLES.put(a[i],a[i+1]);}
 static String[] request(String text){
  Matcher m=Pattern.compile("(?iu)(?:przeczytaj|odczytaj|pokaż|pokaz)\\s+(?:zgłoszenie|zgloszenie|issue)\\s+#?([1-9][0-9]{0,8})\\s+w\\s+repozytorium\\s+"+REPO+"[?!]?").matcher(text.trim());if(m.matches())return new String[]{m.group(2),m.group(1)};
  m=Pattern.compile("(?iu)(?:przeczytaj|odczytaj|pokaż|pokaz)\\s+(?:zgłoszenie|zgloszenie|issue)\\s+(?:nr\\.?\\s*)?([1-9][0-9]?)[?!]?").matcher(text.trim());return m.matches()?new String[]{"",m.group(1)}:null;
 }
 static String[] selected(JSONObject a,int n)throws Exception{
  if(a==null||!"search".equals(a.optString("kind"))||!"issues".equals(a.optString("scope")))throw new IOException(BAD);
  JSONArray rows=a.getJSONArray("links");if(n<1||n>Math.min(5,rows.length()))throw new IOException(BAD);
  URI url=new URI(rows.getJSONObject(n-1).getString("url"));PublicWeb.validate(url);
  Matcher m=Pattern.compile("/"+REPO+"/issues/([1-9][0-9]{0,8})").matcher(url.getRawPath());
  if(!"github.com".equals(url.getHost())||!m.matches())throw new IOException(BAD);
  GithubIssues056.query(m.group(1),"issue");return new String[]{m.group(1),m.group(2)};
 }
 static String excerpt(String body){
  if(body==null)return "(brak tekstu)";List<String> words=new ArrayList<>();boolean fenced=false;
  String[] rows=body.split("\\r\\n|\\r|\\n");for(int i=0;i<Math.min(100,rows.length);i++){
   String l=rows[i].trim();if(l.startsWith("```")||l.startsWith("~~~")){fenced=!fenced;continue;}
   if(fenced||l.isEmpty()||l.startsWith("#")||l.startsWith("<")||l.startsWith("![")||!ProjectReadPolicy.scrub(l).equals(l)||Pattern.compile("(?i)https?://|@|[\\x00-\\x1f]|-----BEGIN |github_pat_|ghp_").matcher(l).find())continue;
   l=l.replaceAll("[`*_<>\\[\\]()]"," ").trim();if(!l.isEmpty())Collections.addAll(words,l.split("\\s+"));if(words.size()>=20)break;
  }
  if(words.isEmpty())return "(brak bezpiecznego fragmentu tekstu)";String s=String.join(" ",words.subList(0,Math.min(20,words.size())));return s.substring(0,Math.min(220,s.length()));
 }
 static String link(String repo,int n){return "https://github.com/"+repo+"/issues/"+n;}
 static String api(String repo,int n){return "https://api.github.com/repos/"+repo+"/issues/"+n;}
 static final class Result{final String answer;final JSONObject anchor;Result(String r,JSONObject a){answer=r;anchor=a;}}
 static final class Issue{String title,state,body,url;int count;}
 static Issue parseIssue(byte[] raw,String repo,int n)throws Exception{
  if(raw.length>CAP)throw new IOException(BAD);JSONObject d=new JSONObject(StandardCharsets.UTF_8.newDecoder().decode(ByteBuffer.wrap(raw)).toString());String url=link(repo,n);
  if(!(d.opt("number") instanceof Integer)||d.getInt("number")!=n||d.has("pull_request")||!(d.opt("title") instanceof String)||!url.equalsIgnoreCase(d.optString("html_url"))||!("https://api.github.com/repos/"+repo).equalsIgnoreCase(d.optString("repository_url"))||!Arrays.asList("open","closed").contains(d.optString("state"))||!(d.opt("comments") instanceof Integer)||d.getInt("comments")<0)throw new IOException(BAD);
  Issue i=new Issue();i.title=excerpt(d.getString("title"));i.state=d.getString("state");i.body=excerpt(d.opt("body") instanceof String?d.getString("body"):null);i.url=url;i.count=d.getInt("comments");return i;
 }
 static List<String> comments(byte[] raw,String repo,int n)throws Exception{
  if(raw.length>CAP)throw new IOException(BAD);JSONArray data=new JSONArray(StandardCharsets.UTF_8.newDecoder().decode(ByteBuffer.wrap(raw)).toString());if(data.length()>3)throw new IOException(BAD);
  List<String> out=new ArrayList<>();Set<Long> seen=new HashSet<>();
  for(int j=0;j<data.length();j++){JSONObject r=data.getJSONObject(j);Object id=r.opt("id");if(!(id instanceof Integer||id instanceof Long))throw new IOException(BAD);long c=((Number)id).longValue();
   if(c<=0||!seen.add(c)||!api(repo,n).equalsIgnoreCase(r.optString("issue_url"))||!(link(repo,n)+"#issuecomment-"+c).equalsIgnoreCase(r.optString("html_url")))throw new IOException(BAD);
   out.add("Komentarz "+(j+1)+" (ID "+c+", związek z repo wg GitHub: "+ROLES.getOrDefault(r.optString("author_association"),"niepotwierdzony związek")+"): "+excerpt(r.opt("body") instanceof String?r.getString("body"):null)+".");
  }return out;
 }
 static Result render(String repo,int n,Issue i,List<String> comments)throws Exception{
  String s="Publiczne zgłoszenie GitHub #"+n+" — "+repo+".\nTytuł: "+i.title+"\nStan: "+("open".equals(i.state)?"otwarte":"zamknięte")+"; liczba komentarzy wg API: "+i.count+".\nKrótki fragment opisu: "+i.body+".";
  for(String row:comments)s+="\n"+row;
  s+="\nOdczytano "+comments.size()+" z maksymalnie 3 pierwszych komentarzy; nie jest to pełna dyskusja ani potwierdzenie rozwiązania. Nie uruchamiam żadnego kodu.\nŹródło: "+i.url;
  return new Result(s,new JSONObject().put("kind","search").put("scope","issue_detail060").put("query",repo+" #"+n).put("links",new JSONArray().put(new JSONObject().put("url",i.url).put("label","Publiczne zgłoszenie #"+n).put("snippet",""))));
 }
 static byte[] fetch(String path)throws Exception{
  PublicWeb.checkCooldown(HOST);HttpsURLConnection c=(HttpsURLConnection)new URL("https://"+HOST+path).openConnection(Proxy.NO_PROXY);
  c.setInstanceFollowRedirects(false);c.setUseCaches(false);c.setConnectTimeout(18000);c.setReadTimeout(18000);c.setRequestMethod("GET");c.setRequestProperty("Accept","application/vnd.github+json");c.setRequestProperty("Accept-Encoding","identity");c.setRequestProperty("User-Agent","BobAI/0.60 public issue details");
  try{int code=c.getResponseCode();if(code==429||code==403&&"0".equals(c.getHeaderField("X-RateLimit-Remaining")))PublicWeb.rateLimit(HOST,c.getHeaderField("Retry-After"));String type=c.getContentType(),enc=c.getHeaderField("Content-Encoding");
   if(code!=200||type==null||!type.toLowerCase(Locale.ROOT).startsWith("application/json")||enc!=null&&!enc.equalsIgnoreCase("identity"))throw new IOException(BAD);
   try(InputStream in=c.getInputStream()){return ArtifactPhoto.readBounded(in,CAP);}
  }finally{c.disconnect();}
 }
 static final LinkedHashMap<String,Entry> cache=new LinkedHashMap<>();
 static final class Entry{final long at;final Result result;Entry(long at,Result r){this.at=at;result=r;}}
 static synchronized Result run(String[] cmd,JSONObject anchor)throws Exception{
  String repo=cmd[0];int n=Integer.parseInt(cmd[1]);if(repo.isEmpty()){String[] s=selected(anchor,n);repo=s[0];n=Integer.parseInt(s[1]);}
  GithubIssues056.query(repo,"issue");if(n<1||n>999999999)throw new IOException(BAD);
  String key=repo.toLowerCase(Locale.ROOT)+"/"+n;long now=android.os.SystemClock.elapsedRealtime();Entry prior=cache.get(key);
  if(prior!=null&&now-prior.at<60000)return new Result(prior.result.answer+"\nZapisany odczyt, bez ponownego łączenia.",prior.result.anchor);
  String base="/repos/"+repo+"/issues/"+n;Issue issue=parseIssue(fetch(base),repo,n);List<String> comments=issue.count==0?Collections.emptyList():comments(fetch(base+"/comments?per_page=3"),repo,n);
  Result r=render(repo,n,issue,comments);if(cache.size()>=8)cache.remove(cache.keySet().iterator().next());cache.put(key,new Entry(android.os.SystemClock.elapsedRealtime(),r));return r;
 }
}
