package pl.localagent.ai;
import java.io.*;import java.net.*;import java.nio.charset.StandardCharsets;import java.util.*;import java.util.concurrent.atomic.*;import com.sun.net.httpserver.*;import org.json.*;
/** Real loopback HTTP request bodies, response envelopes, exact tokenizer counts (synthetic server, no model). */
public final class TestChatOutputRetry073 {
 static void must(boolean v,String m){if(!v)throw new AssertionError(m);}
 static JSONObject response(String finish,String text){return new JSONObject().put("choices",new JSONArray().put(new JSONObject().put("finish_reason",finish).put("message",new JSONObject().put("content",text))));}
 static final String ORIGINAL="Dopracuj poprzedni opis; zostaw wymiary 6 × 4 m i nie zmieniaj dachu.";
 static JSONObject body(){return new JSONObject().put("model","local").put("max_tokens",320).put("temperature",.3).put("messages",new JSONArray().put(new JSONObject().put("role","system").put("content","Odpowiadaj po polsku.")).put(new JSONObject().put("role","user").put("content","Dom 6 × 4 m, płaski dach.")).put(new JSONObject().put("role","assistant").put("content","Opis wcześniejszego domu.")).put(new JSONObject().put("role","user").put("content",ORIGINAL)));}
 static class Local implements AutoCloseable,ContextWindow059.Local {
  final HttpServer s; final ArrayList<String> paths=new ArrayList<>();final ArrayList<JSONObject> payloads=new ArrayList<>();final AtomicBoolean stale=new AtomicBoolean(); final int tokens; final String first,second,partial; final String revokeAt; int completions;
  Local(int tokens,String first,String second,String partial,String revokeAt)throws Exception{this.tokens=tokens;this.first=first;this.second=second;this.partial=partial;this.revokeAt=revokeAt;s=HttpServer.create(new InetSocketAddress(InetAddress.getByName("127.0.0.1"),0),0);s.createContext("/",x->{try{String path=x.getRequestURI().getPath();JSONObject p=new JSONObject(new String(x.getRequestBody().readAllBytes(),StandardCharsets.UTF_8));JSONObject out;
   synchronized(this){paths.add(path);payloads.add(p);if(path.equals("/apply-template")){out=new JSONObject().put("prompt",p.getJSONArray("messages").toString());}else if(path.equals("/tokenize")){JSONArray a=new JSONArray();for(int i=0;i<tokens;i++)a.put(i);out=new JSONObject().put("tokens",a);}else if(path.equals("/v1/chat/completions")){completions++;out=response(completions==1?first:second,completions==1?partial:"Gotowy, nowy opis domu.");}else throw new AssertionError(path);if((path.equals(revokeAt))||(revokeAt.equals("second")&&completions==2))stale.set(true);}
   byte[] b=out.toString().getBytes(StandardCharsets.UTF_8);x.sendResponseHeaders(200,b.length);x.getResponseBody().write(b);}finally{x.close();}});s.start();}
  public JSONObject post(String path,JSONObject request)throws Exception{HttpURLConnection c=(HttpURLConnection)new URL("http://127.0.0.1:"+s.getAddress().getPort()+path).openConnection(Proxy.NO_PROXY);c.setConnectTimeout(2000);c.setReadTimeout(2000);c.setRequestMethod("POST");c.setDoOutput(true);try{try(OutputStream out=c.getOutputStream()){out.write(request.toString().getBytes(StandardCharsets.UTF_8));}must(c.getResponseCode()==200,"actual HTTP");try(InputStream in=c.getInputStream()){return new JSONObject(new String(in.readAllBytes(),StandardCharsets.UTF_8));}}finally{c.disconnect();}}
  public void close(){s.stop(0);}
 }
 static void baseline()throws Exception{try(Local s=new Local(1000,"length","stop","Niedokończony fragment","")){JSONObject b=body();JSONObject a=s.post("/v1/chat/completions",b);try{ConversationFailure070.responseText(a);throw new AssertionError("old length accepted");}catch(ConversationFailure070.Invalid e){must(e.getMessage().contains("Poproś o krótszą"),"old user message");}must(s.completions==1,"old one completion");System.out.println("BASELINE actual HTTP finish=length at max_tokens=320; partial rejected, no result");}}
 static void run(String name,int count,String first,String second,String partial,String revoke,boolean structured,boolean cancel,boolean good,int expectedCalls,int expectedCompletions,int expectedProgress)throws Exception{
  try(Local s=new Local(count,first,second,partial,revoke)){JSONObject b=body();if(structured)b.put("response_format",new JSONObject().put("type","json_object"));String exact=b.toString();JSONObject firstResponse=s.post("/v1/chat/completions",b);AtomicInteger progress=new AtomicInteger();String result=null;Exception failure=null;
   try{JSONObject answer=ChatOutputRetry073.recover(firstResponse,b,2048,s,()->{if(cancel||s.stale.get()){if(cancel)throw new InterruptedException("cancelled");throw new ConversationFailure070.Invalid(ChatOutputRetry073.LIMIT);}},()->progress.incrementAndGet());result=ConversationFailure070.responseText(answer);}catch(Exception e){failure=e;}
   must((failure==null)==good,name+" outcome "+failure);must(s.paths.size()==expectedCalls&&s.completions==expectedCompletions&&progress.get()==expectedProgress,name+" observed "+s.paths+" progress="+progress);must(exact.equals(b.toString()),name+" original changed");must(s.payloads.get(0).toString().equals(exact),name+" original not exact");
   if(s.completions==2){JSONObject retry=s.payloads.get(s.payloads.size()-1);int expected=Math.min(640,2048-count-48);must(retry.getInt("max_tokens")==expected, name+" retry cap");retry.put("max_tokens",320);must(retry.toString().equals(exact),name+" retry changed context or settings");must(s.payloads.get(1).toString().equals(exact)&&s.payloads.get(2).getString("content").equals(b.getJSONArray("messages").toString()),name+" exact template/tokenize");}
   if(good&&s.completions==2)must("Gotowy, nowy opis domu.".equals(result)&&!result.contains(partial),name+" partial leaked");
   if(!good)must(result==null,name+" partial accepted");
   System.out.println("PASS "+name+" HTTP="+s.paths+" completions="+s.completions+" progress="+progress+" final="+(result!=null));
  }
 }
 public static void main(String[] args)throws Exception{
  baseline();String p="Niedokończony fragment";
  run("ordinary exact one regeneration",1000,"length","stop",p,"",false,false,true,4,2,1);
  run("ordinary first stop no extra",1000,"stop","stop",p,"",false,false,true,1,1,0);
  run("smaller proven gain",1480,"length","stop",p,"",false,false,true,4,2,1);
  run("insufficient exact room",1700,"length","stop",p,"",false,false,false,3,1,0);
  run("zero tokenizer evidence",0,"length","stop",p,"",false,false,false,3,1,0);
  run("second length no loop",1000,"length","length",p,"",false,false,false,4,2,1);
  run("second unexpected finish no accept",1000,"length","tool_calls",p,"",false,false,false,4,2,1);
  run("structured never retry",1000,"length","stop",p,"",true,false,false,1,1,0);
  run("owner/foreground stale before counting",1000,"length","stop",p,"/v1/chat/completions",false,false,false,1,1,0);
  run("stale after template before tokenization",1000,"length","stop",p,"/apply-template",false,false,false,2,1,0);
  run("stale after tokenization",1000,"length","stop",p,"/tokenize",false,false,false,3,1,0);
  run("stale after second response no publish",1000,"length","stop",p,"second",false,false,false,4,2,1);
  run("cancel no retry",1000,"length","stop",p,"",false,true,false,1,1,0);
  run("empty partial no retry",1000,"length","stop"," ","",false,false,false,1,1,0);
  System.out.println("PASS actual local HTTP 14 fresh recovery and boundary cases; exact Unicode context; no model/ART/physical inference");
 }
}
