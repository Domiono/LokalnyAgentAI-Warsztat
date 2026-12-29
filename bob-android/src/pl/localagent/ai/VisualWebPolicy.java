package pl.localagent.ai;
import java.io.IOException;
import java.net.URI;
import java.net.URLEncoder;
import java.nio.charset.StandardCharsets;
import java.util.*;
import java.util.regex.Pattern;
/** Address policy for manual, public, uncredentialed visual browsing. */
final class VisualWebPolicy {
 private static final Pattern HOST=Pattern.compile("(?i)(?:[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?\\.)+(?:[a-z]{2,63}|xn--[a-z0-9-]{2,59})");
 private static final Pattern ACTION=Pattern.compile("(?i)(?:^|/)(?:admin|login|logout|signout|signin|sign-in|account|konto|checkout|cart|koszyk|delete|remove|token|password|reset-password|oauth)(?:/|$)");
 private static final Pattern SECRET=Pattern.compile("(?i)(?:^|[&;])(?:access[_-]?token|auth[_-]?token|token|api[_-]?key|password|passwd|secret|session(?:id)?|credential)\\s*=");
 static URI validate(String text)throws Exception {
  if(text==null||text.length()<9||text.length()>1800||text.matches("(?s).*[\\s\\p{Cntrl}].*"))throw new IOException("Niedozwolony lub za długi adres HTTPS.");
  URI u=new URI(text);String host=u.getHost();String scheme=u.getScheme();String raw=u.getRawPath();String path=u.getPath();String query=u.getQuery();
  if(!"https".equalsIgnoreCase(scheme)||host==null||host.length()>253||!HOST.matcher(host).matches()||host.toLowerCase(Locale.ROOT).matches(".*\\.(?:local|localhost|internal|onion|invalid|test|home|lan)$")||u.getUserInfo()!=null||(u.getPort()!=-1&&u.getPort()!=443))throw new IOException("Tylko publiczny HTTPS bez danych logowania.");
  if(raw==null||raw.isEmpty())raw="/";if(path==null||path.isEmpty())path="/";
  if(path.contains("..")||path.contains("\\")||path.matches("(?s).*[\\p{Cntrl}].*")||ACTION.matcher(path).find()||ACTION.matcher(path.replaceAll("(?i)%2f","/")).find()||path.contains("%"))throw new IOException("Niedozwolona ścieżka.");
  if(query!=null&&(query.length()>1000||query.matches("(?s).*[\\p{Cntrl}].*")||SECRET.matcher(query).find()))throw new IOException("Nie wysyłam danych logowania ani kluczy w adresie.");
  String base="https://"+u.getRawAuthority()+raw+(u.getRawQuery()==null?"":"?"+u.getRawQuery());return new URI(new URI(base).toASCIIString());
 }
 static String input(String text)throws Exception {
  String s=text==null?"":text.trim();if(s.isEmpty())throw new IOException("Wpisz adres lub hasło do wyszukania.");
  if(s.contains("://")||s.matches("(?i)^[a-z0-9.-]+\\.[a-z][a-z0-9-]*(?:[/?:#].*)?$"))return validate(s.contains("://")?s:"https://"+s).toString();
  return search(s);
 }
 static String search(String q)throws Exception{return "https://html.duckduckgo.com/html/?q="+URLEncoder.encode(PublicSearchPolicy.check(q),"UTF-8");}
 static boolean allowedMime(String mime){return Arrays.asList("text/html","application/xhtml+xml","text/plain","text/css","image/png","image/jpeg","image/gif","image/webp","image/avif","image/x-icon","image/vnd.microsoft.icon","font/woff","font/woff2","application/font-woff","application/font-woff2").contains(mime);}
 static boolean pageMime(String mime){return Arrays.asList("text/html","application/xhtml+xml","text/plain").contains(mime);}
 static final String CSP="default-src 'none'; script-src 'none'; connect-src 'none'; object-src 'none'; frame-src 'none'; form-action 'none'; base-uri 'none'; img-src https: data:; style-src https: 'unsafe-inline'; font-src https: data:; media-src 'none'";
 static final class Budget {
  private int requests,bytes;private static final int MAX_BYTES=24*1024*1024;
  synchronized void request()throws IOException{if(++requests>64)throw new IOException("Limit 64 zasobów na widok.");}
  synchronized void bytes(int n)throws IOException{if(n<0||bytes>MAX_BYTES-n)throw new IOException("Limit 24 MB na widok.");bytes+=n;}
 }
}
