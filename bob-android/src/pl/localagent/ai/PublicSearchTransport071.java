package pl.localagent.ai;
import java.io.*;
import java.net.*;
import java.nio.charset.StandardCharsets;
import java.util.*;
import javax.net.ssl.*;
/** Exactly one public provider request. Strict existing document framing, not a visual browser navigation. */
final class PublicSearchTransport071 {
 static final class Endpoint {
  final String scope,query,host,path,accept;final int cap;
  Endpoint(String s,String q,String h,String p,String a,int c){scope=s;query=q;host=h;path=p;accept=a;cap=c;}
 }
 static Endpoint endpoint(String scope,String input)throws Exception{
  final String q=PublicSearchPolicy.check(input),v=URLEncoder.encode(q,"UTF-8");
  if("general".equals(scope))return new Endpoint(scope,q,"html.duckduckgo.com","/html/?q="+v,"text/html",1024*1024);
  if("wiki".equals(scope))return new Endpoint(scope,q,"pl.wikipedia.org","/w/rest.php/v1/search/page?q="+v+"&limit=5","application/json",512*1024);
  if("github".equals(scope))return new Endpoint(scope,q,"api.github.com","/search/repositories?q="+v+"&per_page=5","application/json",512*1024);
  throw new IOException("Nieobsługiwane źródło publicznego wyszukiwania.");
 }
 static byte[] read(Endpoint e,InputStream input,long deadline)throws Exception{
  TurnCeiling071.require(TurnCeiling071.Effect.PUBLIC_READ);ResearchStop059.check();
  // Reuse already tested raw headers and body framing, including complete terminal trailer.
  InputStream in=PublicWeb.bounded(input,deadline);String status=PublicHttpHeaders.line(in,200);String[] parts=status.split(" ",3);
  if(parts.length<2||!parts[0].matches("HTTP/1\\.[01]")||!parts[1].matches("[1-5][0-9]{2}"))throw new IOException("Nieprawidłowa odpowiedź HTTP.");
  int code=Integer.parseInt(parts[1]);Map<String,String> headers=PublicHttpHeaders.read(in);ResearchStop059.check();
  if(code==429)PublicWeb.rateLimit(e.host,headers.get("retry-after"));
  if(code!=200)throw new IOException((e.scope.equals("general")?"Wyszukiwarka zwróciła":"Publiczne źródło zwróciło")+" HTTP "+code+".");
  String type=headers.getOrDefault("content-type","").split(";",2)[0].trim().toLowerCase(Locale.ROOT);
  if(e.scope.equals("general")?!Arrays.asList("text/html","application/xhtml+xml").contains(type):!type.equals("application/json"))throw new IOException("Nieobsługiwana odpowiedź źródła.");
  if(!headers.containsKey("content-length")&&!headers.containsKey("transfer-encoding"))throw new IOException("Nie potwierdziłem sposobu przesłania wyników wyszukiwania.");
  return PublicWeb.body(in,headers,e.cap);
 }
 static String fetch(String scope,String input)throws Exception{
  TurnCeiling071.require(TurnCeiling071.Effect.PUBLIC_READ);Endpoint e=endpoint(scope,input);PublicWeb.checkCooldown(e.host);ResearchStop059.check();long deadline=System.nanoTime()+25_000_000_000L;InetAddress ip=PublicWeb.resolvePublic(e.host);ResearchStop059.check();
  if(System.nanoTime()>=deadline)throw new SocketTimeoutException("Upłynął czas odczytu.");
  try(Socket raw=new Socket(Proxy.NO_PROXY)){
   raw.connect(new InetSocketAddress(ip,443),8000);raw.setSoTimeout(8000);SSLSocketFactory factory=(SSLSocketFactory)SSLSocketFactory.getDefault();
   try(SSLSocket tls=(SSLSocket)factory.createSocket(raw,e.host,443,true)){
    SSLParameters params=tls.getSSLParameters();params.setEndpointIdentificationAlgorithm("HTTPS");params.setServerNames(Collections.singletonList(new SNIHostName(e.host)));tls.setSSLParameters(params);tls.startHandshake();ResearchStop059.check();if(System.nanoTime()>=deadline)throw new SocketTimeoutException("Upłynął czas odczytu.");
    tls.getOutputStream().write(("GET "+e.path+" HTTP/1.1\r\nHost: "+e.host+"\r\nUser-Agent: BobAI/0.71 public provider search\r\nAccept: "+e.accept+"\r\nAccept-Encoding: identity\r\nConnection: close\r\n\r\n").getBytes(StandardCharsets.US_ASCII));tls.getOutputStream().flush();
    return new String(read(e,tls.getInputStream(),deadline),StandardCharsets.UTF_8);
   }
  }
 }
}
