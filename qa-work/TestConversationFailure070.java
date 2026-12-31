package pl.localagent.ai;
import java.io.*;import java.net.*;import java.nio.charset.StandardCharsets;import java.util.concurrent.*;
/** Actual JVM grammar and localhost error classification, no app/ART claim. */
public final class TestConversationFailure070{
 static void must(boolean v,String msg){if(!v)throw new AssertionError(msg);}
 static void transport(int status)throws Exception{
  ServerSocket s=new ServerSocket(0,1,InetAddress.getByName("127.0.0.1"));
  ExecutorService ex=Executors.newSingleThreadExecutor();
  Future<?> f=ex.submit(()->{try(Socket c=s.accept();BufferedReader reader=new BufferedReader(new InputStreamReader(c.getInputStream(),StandardCharsets.US_ASCII))){
    String line;while((line=reader.readLine())!=null&&!line.isEmpty()){}
    c.getOutputStream().write(("HTTP/1.1 "+status+" Test\r\nContent-Length: 0\r\nConnection: close\r\n\r\n").getBytes(StandardCharsets.US_ASCII));
   }catch(IOException e){throw new RuntimeException(e);}});
  HttpURLConnection c=(HttpURLConnection)new URL("http://127.0.0.1:"+s.getLocalPort()+"/v1/chat/completions").openConnection(Proxy.NO_PROXY);
  c.setConnectTimeout(2000);c.setReadTimeout(2000);
  try{int got=c.getResponseCode();must(got==status,"actual loopback status");ConversationFailure070.Known k=ConversationFailure070.transport(new IOException("HTTP "+got));
   must(status==400||status==422?k instanceof ConversationFailure070.Invalid:k instanceof ConversationFailure070.Unavailable,"class");
  }finally{c.disconnect();f.get(3,TimeUnit.SECONDS);s.close();ex.shutdownNow();}
 }
 static void bad(Object val,String finish)throws Exception{
  try{ConversationFailure070.textValue(val,finish);throw new AssertionError("malformed text accepted");}catch(ConversationFailure070.Invalid expected){}
 }
 public static void main(String[] args)throws Exception{
  String[] held={"Jakie są zalety i wady tego rozwiązania?","Wyjaśnij mi to dokładniej, proszę.","Przeszukaj internet o tym projekcie","Jakie są jego wady?","Wyszukaj w internecie","Co to znaczy?","Zrób to krócej","Jak to działa?","Podaj szczegóły tego pomysłu","sprawdz to ponownie"};
  String[] standalone={"Co to jest „Python”?","Co to jest Python?","Przeszukaj internet o PostgreSQL","Sprawdź strukturę CSV w pliku Tabela.csv","Napisz wiersz o górach.","Napisz opis towaru i jego ceny","Możesz korzystać z internetu?","Wróć do ostatniej poprawki","Nowe pytanie, jak działa Java?","Wyszukaj w internecie informacje o teście jednostkowym"};
  for(String q:held)must(ConversationFailure070.unresolvedReference(q),"held "+q);
  for(String q:standalone)must(!ConversationFailure070.unresolvedReference(q),"new "+q);
  must("orphan".equals(ConversationFailure070.boundary("user",null)),"orphan");
  must("interrupted".equals(ConversationFailure070.boundary("assistant",ModelStop059.KIND)),"interrupted");
  must(ConversationFailure070.boundary("assistant","writing")==null&&ConversationFailure070.boundary("assistant",null)==null,"completed");
  must(ConversationFailure070.ordinary("chat")&&ConversationFailure070.ordinary("writing")&&!ConversationFailure070.ordinary("programming"),"scope");
  bad(null,"stop");bad(123,"stop");bad("  ","stop");bad("\u00A0","stop");bad("\uFFFD","stop");bad("\uD800","stop");bad("partial","length");StringBuilder longText=new StringBuilder();for(int i=0;i<8001;i++)longText.append("x");bad(longText.toString(),"stop");
  must("Witaj.".equals(ConversationFailure070.textValue("  Witaj. ","stop")),"exact valid");
  transport(503);transport(400);transport(422);
  int port;try(ServerSocket closed=new ServerSocket(0,1,InetAddress.getByName("127.0.0.1"))){port=closed.getLocalPort();}
  HttpURLConnection refused=(HttpURLConnection)new URL("http://127.0.0.1:"+port+"/v1/chat/completions").openConnection(Proxy.NO_PROXY);refused.setConnectTimeout(500);refused.setReadTimeout(500);
  try{refused.getResponseCode();throw new AssertionError("closed port unexpectedly open");}catch(IOException unavailable){must(ConversationFailure070.transport(unavailable) instanceof ConversationFailure070.Unavailable,"actual refused");}finally{refused.disconnect();}
  if(args.length>0&&"art".equals(args[0])){
   // Actual org.json Android runtime only, JVM android.jar is a stub.
   try{ConversationFailure070.responseText(new org.json.JSONObject("{\"choices\":[]}"));throw new AssertionError("empty choices");}catch(ConversationFailure070.Invalid expected){}
   try{ConversationFailure070.responseText(new org.json.JSONObject("{\"choices\":[{\"finish_reason\":5,\"message\":{\"content\":\"abc\"}}]}"));throw new AssertionError("bad finish");}catch(ConversationFailure070.Invalid expected){}
   must("Działa.".equals(ConversationFailure070.responseText(new org.json.JSONObject("{\"choices\":[{\"finish_reason\":\"stop\",\"message\":{\"content\":\"Działa.\"}}]}"))),"actual JSON");
   System.out.println("PASS actual Android JSON model choice malformed/valid");
  }
  System.out.println("PASS JVM 10 unbound +10 standalone grammatical cases, boundary and ordinary scope, eight malformed text values, valid text, actual local HTTP 503/400/422 and closed port distinct");
 }
}
