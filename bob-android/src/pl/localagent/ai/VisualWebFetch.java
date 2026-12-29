package pl.localagent.ai;
import java.io.*;
import java.net.*;
import java.nio.charset.StandardCharsets;
import java.util.*;
import javax.net.ssl.*;
/** Pins each actual TLS connection to a checked public IPv4; no cookies, proxy, auth or POST. */
final class VisualWebFetch {
 static final int RESOURCE_CAP=4*1024*1024;
 static final class Result {final String url,mime;final byte[] bytes;Result(String u,String m,byte[] b){url=u;mime=m;bytes=b;}}
 private static InetAddress resolve(String host)throws Exception{
  InetAddress selected=null;for(InetAddress addr:InetAddress.getAllByName(host)){if(addr instanceof Inet4Address){if(!PublicWeb.publicIP(addr))throw new IOException("Adres prywatny lub zastrzeżony.");if(selected==null)selected=addr;}}
  if(selected==null)throw new IOException("Brak publicznego IPv4.");return selected;
 }
 private static String line(InputStream in,int max)throws IOException{
  ByteArrayOutputStream o=new ByteArrayOutputStream();int c;
  while((c=in.read())!=-1&&c!='\n'){if(o.size()>=max)throw new IOException("Za długi nagłówek HTTP.");if(c!='\r')o.write(c);}
  if(c==-1)throw new EOFException();return o.toString("ISO-8859-1");
 }
 private static void block(InputStream in,ByteArrayOutputStream out,VisualWebPolicy.Budget budget,int count,int cap)throws IOException{
  byte[] buf=new byte[8192];int remaining=count;
  while(remaining!=0){int k=in.read(buf,0,remaining<0?buf.length:Math.min(remaining,buf.length));if(k<0){if(remaining>0)throw new EOFException();break;}if(out.size()>cap-k)throw new IOException("Za duży zasób.");budget.bytes(k);out.write(buf,0,k);if(remaining>0)remaining-=k;}
 }
 static byte[] body(InputStream in,Map<String,String> headers,VisualWebPolicy.Budget budget,int cap)throws IOException{
  String enc=headers.getOrDefault("content-encoding","identity"),te=headers.getOrDefault("transfer-encoding","");if(!enc.equalsIgnoreCase("identity"))throw new IOException("Nieobsługiwana kompresja zasobu.");
  ByteArrayOutputStream out=new ByteArrayOutputStream();if(!te.isEmpty()&&headers.containsKey("content-length"))throw new IOException("Sprzeczne nagłówki.");
  if(te.equalsIgnoreCase("chunked")){while(true){String hex=line(in,80).split(";",2)[0].trim();int n;try{n=Integer.parseInt(hex,16);}catch(Exception e){throw new IOException("Nieprawidłowy fragment HTTP.");}if(n==0)break;if(n<0||out.size()>cap-n)throw new IOException("Za duży zasób.");block(in,out,budget,n,cap);if(!line(in,2).isEmpty())throw new IOException("Nieprawidłowy separator.");}}
  else if(te.isEmpty()){int n=-1;if(headers.containsKey("content-length")){try{n=Integer.parseInt(headers.get("content-length"));}catch(Exception e){throw new IOException("Nieprawidłowa długość.");}if(n<0||n>cap)throw new IOException("Za duży zasób.");}block(in,out,budget,n,cap);}
  else throw new IOException("Nieobsługiwany transfer.");return out.toByteArray();
 }
 static Result get(String address,VisualWebPolicy.Budget budget,boolean page)throws Exception{return get(address,budget,page,null);}
 static Result get(String address,VisualWebPolicy.Budget budget,boolean page,String requiredHost)throws Exception {
  URI u=VisualWebPolicy.validate(address);long deadline=System.nanoTime()+25_000_000_000L;
  for(int step=0;step<4;step++){
   budget.request();if(System.nanoTime()>deadline)throw new SocketTimeoutException("Upłynął czas odczytu.");String host=u.getHost(),path=u.getRawPath();if(requiredHost!=null&&!requiredHost.equalsIgnoreCase(host))throw new IOException("Wyszukiwarka przekierowała do innej domeny.");if(u.getRawQuery()!=null)path+="?"+u.getRawQuery();InetAddress ip=resolve(host);
   try(Socket raw=new Socket(Proxy.NO_PROXY)){raw.connect(new InetSocketAddress(ip,443),8000);raw.setSoTimeout(8000);SSLSocketFactory factory=(SSLSocketFactory)SSLSocketFactory.getDefault();
    try(SSLSocket tls=(SSLSocket)factory.createSocket(raw,host,443,true)){SSLParameters params=tls.getSSLParameters();params.setEndpointIdentificationAlgorithm("HTTPS");params.setServerNames(Collections.singletonList(new SNIHostName(host)));tls.setSSLParameters(params);tls.startHandshake();
     tls.getOutputStream().write(("GET "+path+" HTTP/1.1\r\nHost: "+host+"\r\nUser-Agent: BobAI/0.31 public visual reader\r\nAccept: text/html,text/css,image/*,font/woff2,*/*;q=0.1\r\nAccept-Encoding: identity\r\nConnection: close\r\n\r\n").getBytes(StandardCharsets.US_ASCII));tls.getOutputStream().flush();
     InputStream in=new BufferedInputStream(tls.getInputStream());String[] status=line(in,200).split(" ",3);if(status.length<2||!status[0].startsWith("HTTP/1."))throw new IOException("Nieprawidłowy HTTP.");int code=Integer.parseInt(status[1]);Map<String,String> headers=new HashMap<>();
     for(int i=0;i<100;i++){String row=line(in,4096);if(row.isEmpty())break;int split=row.indexOf(':');if(split<1)throw new IOException("Nieprawidłowy nagłówek.");String k=row.substring(0,split).toLowerCase(Locale.ROOT),v=row.substring(split+1).trim();if(headers.putIfAbsent(k,v)!=null&&Arrays.asList("content-length","transfer-encoding","location","content-type","content-encoding").contains(k))throw new IOException("Niejednoznaczny nagłówek.");if(i==99)throw new IOException("Za dużo nagłówków.");}
     if(Arrays.asList(301,302,303,307,308).contains(code)){String loc=headers.get("location");if(loc==null)throw new IOException("Brak adresu przekierowania.");u=VisualWebPolicy.validate(u.resolve(loc).toString());continue;}
     if(code!=200)throw new IOException("HTTP "+code+". Nie omijam ograniczeń strony.");String mime=headers.getOrDefault("content-type","").split(";")[0].trim().toLowerCase(Locale.ROOT);
     if(!VisualWebPolicy.allowedMime(mime)||(page&&!VisualWebPolicy.pageMime(mime)))throw new IOException("Nieobsługiwany typ treści.");return new Result(u.toString(),mime,body(in,headers,budget,RESOURCE_CAP));
    }
   }
  }
  throw new IOException("Za dużo przekierowań.");
 }
}
