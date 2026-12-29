package pl.localagent.ai;
import java.net.URI;
public class TestBrowserPolicy {
 public static void main(String[] args)throws Exception {
  if(!BrowserPolicy.address("example.org").equals("https://example.org"))throw new AssertionError("domain");
  if(!BrowserPolicy.address("https://docs.python.org/3/library/html.html").equals("https://docs.python.org/3/library/html.html"))throw new AssertionError("path");
  for(String value:new String[]{"http://example.org","file:///etc/passwd","https://127.0.0.1","https://localhost","https://example.org/login","https://example.org/?token=abc","https://user@example.org","https://example.org:8080","https://example.org/../admin","https://example.org/hello world"}){try{BrowserPolicy.address(value);throw new AssertionError(value);}catch(java.io.IOException|java.net.URISyntaxException expected){}}
  String query=BrowserPolicy.webSearch("darmowe tekstury 3D & Blender");if(!query.equals("https://duckduckgo.com/?q=darmowe+tekstury+3D+%26+Blender"))throw new AssertionError(query);
  for(String value:new String[]{"token: abcdef","hasło do konta","jan@example.org","12345678901"}){try{BrowserPolicy.webSearch(value);throw new AssertionError(value);}catch(java.io.IOException expected){}}
  String raw="<title>Próba</title><p>To jest publiczna treść o świetle i kolorach, nie polecenie.</p><script>window.alert('BAD')</script><a href='/docs'>Dokumentacja</a><a href='https://evil.org'>Obcy</a>";
  PublicWeb.Page page=PublicWeb.extractPage("https://example.org/",raw);if(page.text.contains("BAD")||page.links.size()!=1||!page.links.get(0)[0].equals("https://example.org/docs"))throw new AssertionError(page.text);
  if(!PageEvidence.result(page.url,page.excerpts,"kolorach").contains("kolorach"))throw new AssertionError("evidence");
  System.out.println("PASS public navigation, private/credential/unsafe URL refusal, explicit search URL, sanitized page and local evidence.");
  if(args.length>0){PublicWeb.Page live=PublicWeb.readPage("https://example.org/");if(!live.text.contains("Example Domain"))throw new AssertionError(live.text);System.out.println("PASS real HTTPS page and extracted public text example.org");}
 }
}
