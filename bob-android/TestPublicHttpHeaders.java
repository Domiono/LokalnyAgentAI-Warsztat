package pl.localagent.ai;
import java.io.*;
import java.nio.charset.StandardCharsets;
final class TestPublicHttpHeaders {
 static String repeat(int n){char[] chars=new char[n];java.util.Arrays.fill(chars,'x');return new String(chars);}
 static java.util.Map<String,String> read(String x)throws Exception{return PublicHttpHeaders.read(new ByteArrayInputStream(x.getBytes(StandardCharsets.ISO_8859_1)));}
 static void check(boolean ok,String name){if(!ok)throw new AssertionError(name);}
 public static void main(String[] args)throws Exception{
  check(read("Content-Security-Policy: "+repeat(6000)+"\r\nContent-Type: text/html\r\n\r\n").get("content-security-policy").length()==6000,"legitimate long CSP");
  check(read("Cache-Control: public, max-age=100\r\nCache-Control: no-store\r\n\r\n").get("cache-control").contains("no-store"),"all cache directives retained");
  for(String blocked:new String[]{"X: "+repeat(17000)+"\r\n\r\n","X-1: "+repeat(14000)+"\r\nX-2: "+repeat(14000)+"\r\nX-3: "+repeat(14000)+"\r\nX-4: "+repeat(14000)+"\r\nX-5: "+repeat(14000)+"\r\n\r\n","Content-Length: 1\r\nContent-Length: 2\r\n\r\n","invalid name: x\r\n\r\n"}){
   boolean refused=false;try{read(blocked);}catch(IOException e){refused=true;}check(refused,"bounded and unambiguous");
  }
  System.out.println("PASS: CSP >4KB accepted, overlong/aggregate/duplicate invalid headers refused.");
 }
}
