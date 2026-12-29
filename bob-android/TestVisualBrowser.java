package pl.localagent.ai;
import java.io.*;
import java.net.*;
import java.nio.charset.StandardCharsets;
import java.util.*;
public final class TestVisualBrowser{
 static void fail(String url)throws Exception{try{VisualWebPolicy.validate(url);throw new AssertionError(url);}catch(IOException|URISyntaxException expected){}}
 static void bodyFail(String data,Map<String,String> headers,int cap)throws Exception{try{VisualWebFetch.body(new ByteArrayInputStream(data.getBytes("UTF-8")),headers,new VisualWebPolicy.Budget(),cap);throw new AssertionError("unsafe body");}catch(IOException expected){}}
 public static void main(String[] args)throws Exception{
  if(!VisualWebPolicy.input("example.org").equals("https://example.org/"))throw new AssertionError("domain");
  if(!VisualWebPolicy.input("publiczne tekstury 3d").contains("duckduckgo.com/html/?q=publiczne+tekstury+3d"))throw new AssertionError("search");
  if(!VisualWebPolicy.validate("https://example.org/?q=hello%20world#top").toString().equals("https://example.org/?q=hello%20world"))throw new AssertionError("query/fragment");
  for(String u:new String[]{"http://example.org","file:///etc/passwd","https://127.0.0.1:8080","https://localhost","https://example.local/","https://example.org:8080","https://user@example.org/","https://example.org/login","https://example.org/%6cogin","https://example.org/?access_token=secret","https://example.org/?foo=1&api_key=xyz","https://example.org/hello%0aworld","https://example.org/../admin"})fail(u);
  for(String ip:new String[]{"127.0.0.1","10.10.10.10","192.168.1.1","169.254.169.254","100.64.0.1","198.18.1.2"})if(PublicWeb.publicIP(InetAddress.getByName(ip)))throw new AssertionError(ip);
  if(!VisualWebPolicy.allowedMime("image/png")||!VisualWebPolicy.allowedMime("text/css")||VisualWebPolicy.allowedMime("application/javascript")||VisualWebPolicy.allowedMime("application/octet-stream")||!VisualWebPolicy.CSP.contains("script-src 'none'"))throw new AssertionError("MIME/CSP");
  byte[] a=VisualWebFetch.body(new ByteArrayInputStream("4\r\nABCD\r\n0\r\n\r\n".getBytes("UTF-8")),Collections.singletonMap("transfer-encoding","chunked"),new VisualWebPolicy.Budget(),8);if(!new String(a,StandardCharsets.UTF_8).equals("ABCD"))throw new AssertionError("chunked");
  bodyFail("12345",Collections.singletonMap("content-length","5"),4);bodyFail("12345",Collections.emptyMap(),4);bodyFail("1\r\na\r\n0\r\n\r\n",new HashMap<String,String>(){{put("content-length","1");put("transfer-encoding","chunked");}},8);bodyFail("abc",Collections.singletonMap("content-encoding","gzip"),8);
  VisualWebPolicy.Budget b=new VisualWebPolicy.Budget();for(int i=0;i<64;i++)b.request();try{b.request();throw new AssertionError("requests");}catch(IOException expected){};b.bytes(24*1024*1024);try{b.bytes(1);throw new AssertionError("budget");}catch(IOException expected){}
  System.out.println("PASS policies, URL/refusal, private IP, MIME, script CSP, bounded HTTP/chunked, request/resource limits.");
  if(args.length>0){VisualWebPolicy.Budget live=new VisualWebPolicy.Budget();VisualWebFetch.Result html=VisualWebFetch.get("https://example.org/",live,true);if(!new String(html.bytes,StandardCharsets.UTF_8).contains("Example Domain"))throw new AssertionError("HTML");System.out.println("PASS actual HTTPS HTML bytes: "+html.bytes.length);
   VisualWebFetch.Result css=VisualWebFetch.get("https://docs.python.org/3/_static/pydoctheme.css",live,false);if(!css.mime.equals("text/css")||css.bytes.length<100)throw new AssertionError("CSS");System.out.println("PASS actual public CSS bytes: "+css.bytes.length);
   VisualWebFetch.Result png=VisualWebFetch.get("https://www.python.org/static/img/python-logo.png",live,false);if(!png.mime.equals("image/png")||png.bytes.length<100||png.bytes[0]!=(byte)137||png.bytes[1]!='P')throw new AssertionError("PNG");System.out.println("PASS actual public PNG bytes: "+png.bytes.length);
  }
 }
}
