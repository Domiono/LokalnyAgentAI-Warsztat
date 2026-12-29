package pl.localagent.ai;
import java.net.URI;
import java.net.URLEncoder;
import java.io.IOException;
/** Explicit user navigation only; no private URLs, session or credential forwarding. */
final class BrowserPolicy {
 static String address(String text)throws Exception {
  String s=text==null?"":text.trim();
  if(s.length()==0||s.length()>560||s.matches(".*\\s.*"))throw new IOException("Wpisz publiczny adres HTTPS.");
  if(!s.contains("://"))s="https://"+s;
  URI u=new URI(s);PublicWeb.validate(u);return u.toString();
 }
 static String webSearch(String query)throws Exception {
  return "https://duckduckgo.com/?q="+URLEncoder.encode(PublicSearchPolicy.check(query),"UTF-8");
 }
}
