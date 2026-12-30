package pl.localagent.ai;
import java.io.*;
import java.net.URI;
import java.nio.*;
import java.nio.charset.*;
import java.security.*;
import java.text.SimpleDateFormat;
import java.util.*;
import java.util.regex.*;
import org.json.*;
final class GithubOverview061 {
 static final String BAD="Nie potwierdziłem publicznych informacji o repozytorium. Podaj nazwę właściciel/repozytorium lub numer wyniku GitHub.";
 static String[] request(String t){
  if(t==null||t.length()>200)return null;
  Matcher m=Pattern.compile("(?iu)(?:sprawdź|sprawdz|oceń|ocen|pokaż|pokaz)\\s+(?:repozytorium|projekt GitHub)\\s+"+GithubIssues056.REPO+"(?:\\s+(?:czy jest aktywne|pod kątem wykorzystania|pod katem wykorzystania))?[ .!?]*").matcher(t.trim());
  if(m.matches())return new String[]{m.group(1),"0"};
  m=Pattern.compile("(?iu)(?:sprawdź|sprawdz|oceń|ocen)\\s+repozytorium\\s+(?:nr\\.?\\s*)?([1-5])[ .!?]*").matcher(t.trim());return m.matches()?new String[]{"",m.group(1)}:null;
 }
 static String selected(JSONObject a,int n)throws Exception{
  if(a==null||!"search".equals(a.optString("kind"))||!"github".equals(a.optString("scope")))throw new IOException(BAD);
  JSONArray links=a.getJSONArray("links");if(n<1||n>Math.min(5,links.length()))throw new IOException(BAD);
  URI u=new URI(links.getJSONObject(n-1).getString("url"));String path=PublicWeb.validate(u);
  Matcher m=Pattern.compile("/"+GithubIssues056.REPO).matcher(path);
  if(!"github.com".equals(u.getHost())||!m.matches())throw new IOException(BAD);
  GithubIssues056.query(m.group(1),"repo");return m.group(1);
 }
 static JSONObject json(byte[] raw)throws Exception{
  if(raw.length>GithubIssues056.CAP)throw new IOException(BAD);
  return new JSONObject(StandardCharsets.UTF_8.newDecoder().decode(ByteBuffer.wrap(raw)).toString());
 }
 static long count(JSONObject d,String k)throws Exception{
  Object v=d.opt(k);if(!(v instanceof Integer||v instanceof Long))throw new IOException(BAD);
  long n=((Number)v).longValue();if(n<0||n>1000000000L)throw new IOException(BAD);return n;
 }
 static String digest(byte[] raw)throws Exception{
  MessageDigest md=MessageDigest.getInstance("SHA-1");md.update(("blob "+raw.length+"\0").getBytes(StandardCharsets.US_ASCII));byte[] h=md.digest(raw);StringBuilder s=new StringBuilder();for(byte b:h)s.append(String.format(Locale.ROOT,"%02x",b&255));return s.toString();
 }
 static String plainExcerpt(String body){
  StringBuilder marked=new StringBuilder();boolean fenced=false;
  for(String row:body.replace("\r\n","\n").replace("\r","\n").split("\\n",-1)){
   String l=row.trim();boolean boundary=l.startsWith("```")||l.startsWith("~~~");
   marked.append(fenced||boundary?"~":row).append('\n');if(boundary)fenced=!fenced;
  }
  String[] paragraphs=marked.toString().split("\\n[ \\t]*\\n");
  for(int i=0;i<Math.min(80,paragraphs.length);i++){
   String[] rows=paragraphs[i].trim().split("\\n");if(rows.length>20)continue;
   boolean held=false;
   for(String line:rows){
    String l=line.trim();
    if(l.isEmpty()||!ProjectReadPolicy.scrub(l).equals(l)){held=true;break;}
    for(String prefix:new String[]{"#","<","![","- ","* ",">","|","`","~","="})if(l.startsWith(prefix)){held=true;break;}
    if(held)break;
   }
   if(held)continue;
   String joined=String.join(" ",rows);StringBuilder normalized=new StringBuilder();boolean space=false,bad=false;
   for(int at=0;at<joined.length();){
    int cp=joined.codePointAt(at);at+=Character.charCount(cp);
    if(Character.isWhitespace(cp)||Character.isSpaceChar(cp)){if(normalized.length()>0)space=true;continue;}
    if(cp<32||cp==127||"<>[]{}*_`~|".indexOf(cp)>=0){bad=true;break;}
    if(space){normalized.append(' ');space=false;}normalized.appendCodePoint(cp);
   }
   String text=normalized.toString(),lower=text.toLowerCase(Locale.ROOT);
   if(bad||text.isEmpty()||!Character.isUpperCase(text.codePointAt(0))||lower.contains("http://")||lower.contains("https://")||text.contains("@")||lower.contains("-----begin ")||lower.contains("github_pat_")||lower.contains("ghp_"))continue;
   String[] words=text.split(" ");if(words.length<5)continue;List<String> out=new ArrayList<>();int length=0;
   for(int j=0;j<Math.min(20,words.length);j++){int added=words[j].length()+(out.isEmpty()?0:1);if(length+added>220)break;out.add(words[j]);length+=added;}
   if(out.size()>=5)return String.join(" ",out);
  }return "";
 }
 static String[] readme(byte[] bytes,String repo)throws Exception{
  JSONObject d=json(bytes);String path=d.getString("path"),sha=d.getString("sha"),url=d.getString("html_url");
  long size=count(d,"size");if(size>128*1024||!GithubTree058.safe(path)||!path.substring(path.lastIndexOf('/')+1).matches("(?i)readme(?:\\.(?:md|markdown|rst|txt))?")||!"file".equals(d.optString("type"))||!d.isNull("target")||!d.isNull("submodule_git_url")||!"base64".equals(d.optString("encoding"))||!sha.matches("[a-f0-9]{40}"))throw new IOException(BAD);
  URI u=new URI(url);String link=PublicWeb.validate(u);if(!"github.com".equals(u.getHost())||!link.toLowerCase(Locale.ROOT).startsWith(("/"+repo+"/blob/").toLowerCase(Locale.ROOT))||!link.endsWith("/"+path))throw new IOException(BAD);
  String encoded=d.getString("content").replace("\n","").replace("\r","");
  byte[] raw=java.util.Base64.getDecoder().decode(encoded);if(raw.length!=size||!digest(raw).equals(sha))throw new IOException(BAD);
  String body=StandardCharsets.UTF_8.newDecoder().decode(ByteBuffer.wrap(raw)).toString().replaceFirst("^\\uFEFF","");
  for(int j=0;j<body.length();j++){char c=body.charAt(j);if(c<32&&c!='\r'&&c!='\n'&&c!='\t'||c==127)throw new IOException(BAD);}
  if(Pattern.compile("-----BEGIN .*PRIVATE KEY-----").matcher(body).find())throw new IOException(BAD);
  return new String[]{path,sha,url,plainExcerpt(body)};
 }
 static GithubIssueDetail060.Result run(String[] cmd,JSONObject anchor)throws Exception{
  String repo=cmd[0].isEmpty()?selected(anchor,Integer.parseInt(cmd[1])):cmd[0];GithubIssues056.query(repo,"repo");
  String base="/repos/"+repo,url="https://github.com/"+repo;
  JSONObject d=json(GithubIssueDetail060.fetch(base));
  if(!repo.equalsIgnoreCase(d.optString("full_name"))||!url.equalsIgnoreCase(d.optString("html_url"))||!Boolean.FALSE.equals(d.opt("private"))||!"public".equals(d.optString("visibility")))throw new IOException(BAD);
  for(String k:new String[]{"archived","disabled","fork"})if(!(d.opt(k) instanceof Boolean))throw new IOException(BAD);
  long stars=count(d,"stargazers_count"),forks=count(d,"forks_count"),issues=count(d,"open_issues_count");
  String branch=d.getString("default_branch"),pushed=d.getString("pushed_at");
  if(branch.length()>100||!branch.matches("[A-Za-z0-9_.-]+(?:/[A-Za-z0-9_.-]+){0,4}")||branch.contains("..")||!pushed.matches("\\d{4}-\\d\\d-\\d\\dT\\d\\d:\\d\\d:\\d\\dZ"))throw new IOException(BAD);
  SimpleDateFormat fmt=new SimpleDateFormat("yyyy-MM-dd'T'HH:mm:ss'Z'",Locale.ROOT);fmt.setLenient(false);fmt.setTimeZone(TimeZone.getTimeZone("UTC"));fmt.parse(pushed);
  JSONObject lic=d.optJSONObject("license");String spdx=lic==null?"":lic.optString("spdx_id");if(!spdx.matches("[A-Za-z0-9][A-Za-z0-9_.+-]{0,80}")||spdx.equals("NOASSERTION"))spdx="nie potwierdzono";
  String state=d.getBoolean("archived")?"zarchiwizowane":d.getBoolean("disabled")?"wyłączone":"niezarchiwizowane";
  String answer="Publiczne repozytorium GitHub: "+repo+".\nStan: "+state+"; "+(d.getBoolean("fork")?"fork.":"nie jest forkiem.")+"\nOstatni push wg GitHub: "+pushed+" (UTC).\nDomyślna gałąź: "+branch+".\nGwiazdki: "+stars+"; forki: "+forks+"; otwarte zgłoszenia i PR wg GitHub: "+issues+".\nLicencja wykryta przez GitHub: "+spdx+".";
  JSONArray links=new JSONArray().put(new JSONObject().put("url",url).put("label","Repozytorium").put("snippet",""));
  try{String[] r=readme(GithubIssueDetail060.fetch(base+"/readme"),repo);answer+="\nREADME: "+r[0]+" (zweryfikowany blob "+r[1].substring(0,12)+")."+(r[3].isEmpty()?"\nNie znalazłem krótkiego ciągłego fragmentu README bez odsyłaczy i znaczników.":"\nKrótki cytat z README: „"+r[3]+"”.")+"\nŹródło README: "+r[2];links.put(new JSONObject().put("url",r[2]).put("label","README").put("snippet",""));}
  catch(Exception unavailable){answer+="\nNie potwierdziłem README; nie zgaduję jego treści.";}
  answer+="\nTo dane do wstępnej oceny, nie dowód jakości, bezpieczeństwa, kompatybilności ani praw do wszystkich zasobów. Nie pobierałem projektu ani nie uruchamiałem kodu.\nŹródło: "+url;
  return new GithubIssueDetail060.Result(answer,new JSONObject().put("kind","search").put("scope","repo_overview061").put("query",repo).put("links",links));
 }
}
